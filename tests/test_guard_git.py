"""Tests for the PreToolUse guard .claude/hooks/guard-git.sh.

Every rule gets at least one allowed and one blocked case. The tests build
throwaway Git repos in a temp folder and need bash, git and python3.

    python3 -m unittest discover -s tests -v
"""

import json
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(ROOT, ".claude", "hooks", "guard-git.sh")
BASH = shutil.which("bash") or "/bin/bash"


class GuardTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="guard-git-test-")
        cls.on_main = os.path.join(cls.tmp, "on-main")
        cls.on_branch = os.path.join(cls.tmp, "on-branch")
        subprocess.run(["git", "init", "-q", "-b", "main", cls.on_main], check=True)
        subprocess.run(["git", "init", "-q", "-b", "fix/1-x", cls.on_branch], check=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_hook(self, payload, env=None):
        data = payload if isinstance(payload, str) else json.dumps(payload)
        e = {k: v for k, v in os.environ.items() if not k.startswith("NORTHREPO_")}
        e.update(env or {})
        r = subprocess.run([BASH, HOOK], input=data, capture_output=True, text=True, env=e, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        if not r.stdout.strip():
            return "allow"
        return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"]

    def check(self, cases, cwd=None, env=None):
        for command, want in cases:
            with self.subTest(command=command):
                got = self.run_hook({"tool_name": "Bash", "tool_input": {"command": command},
                                     "cwd": cwd or self.on_main}, env)
                self.assertEqual(got, want)

    def test_push_from_main(self):
        self.check([
            ("git push", "deny"),
            ("git push origin main", "deny"),
            ('git push origin "main"', "deny"),
            ("git push origin HEAD", "deny"),
            ("git push origin HEAD:main", "deny"),
            ("git push origin fix/x:refs/heads/master", "deny"),
            ("git status && git push origin main", "deny"),
            ("git status\ngit push origin main", "deny"),
            ("git push -u origin fix/1-x 2>&1", "allow"),
            (f"git -C {self.on_branch} push", "allow"),
            (f"cd {self.on_branch} && git push", "allow"),
        ])

    def test_common_spellings(self):
        self.check([
            ("git push origin \\\n  main", "deny"),
            ("git push origin fix/1-x \\\n  --force", "deny"),
            ("(git push origin main)", "deny"),
            ("/usr/bin/git push origin main", "deny"),
            ("git switch main && git push", "deny"),
            ("git checkout main\ngit push", "deny"),
            ("git switch -c fix/2-y && git push -u origin HEAD", "allow"),
            (f"cd {self.on_main}; git push", "deny"),
            (f"pushd {self.on_main} && git push", "deny"),
            ("git push origin $BRANCH", "ask"),
            ('git push origin "$BRANCH"', "ask"),
            ("git --git-dir=/x/.git push", "ask"),
        ], cwd=self.on_branch)

    def test_unusual_spellings(self):
        """The shell reads all of these as a push to main."""
        self.check([
            ('git push origin ma""in', "deny"),
            ("git push origin ma''in", "deny"),
            ("git push origin m'ai'n", "deny"),
            ("git push origin m\\ain", "deny"),
            ('git pu""sh origin main', "deny"),
            ("g\\it push origin main", "deny"),
            ("git push origin x:heads/main", "deny"),
            ("echo $(git push origin main)", "deny"),
            ("bash -c $'git push origin main'", "deny"),
        ], cwd=self.on_branch)

    def test_unclear_push_asks(self):
        self.check([
            ("git push origin 'refs/heads/*:refs/heads/*'", "ask"),
            ("git push origin refs/heads/*:refs/heads/*", "ask"),
            ("git push origin {main,x}", "ask"),
            ("git push origin $'main'", "ask"),
            ("git push origin :", "ask"),
            ("`git push origin main`", "ask"),
            ("g=git; $g push origin main", "ask"),
            ("${g} push origin main", "ask"),
            ('c="git push origin main"; $c', "ask"),
            ("p=push; git $p origin main", "ask"),
            ("git -c alias.p=push p origin main", "ask"),
            ("echo main | xargs git push origin", "ask"),
        ], cwd=self.on_branch)

    def test_unusual_but_harmless(self):
        self.check([
            ('git push origin "fix/1-x"', "allow"),
            ("git push origin fix/ma''in-menu", "allow"),
            ("$ANDROID_HOME/platform-tools/adb push a.txt /sdcard/", "allow"),
            ('"$HOME/bin/tool" --version', "allow"),
            ('git commit -m "git push: ma\\"in"', "allow"),
            ("find . -name '*.md' -exec grep -l push {} \\;", "allow"),
            ("git -c color.ui=never log --oneline", "allow"),
            ('G="env -u X gh"; $G pr comment 1 --body "git push origin main"', "allow"),
            ("git checkout -- main && git push", "allow"),
            ("git push origin docs/heads/main-page", "allow"),
        ], cwd=self.on_branch)

    def test_harmless_text(self):
        self.check([
            ("git push origin fix/1-x # main", "allow"),
            ("echo git push origin main", "allow"),
            ("cat > x.sh <<'EOF'\ngit push origin main\nEOF", "allow"),
            ("gh api repos/o/r/issues -f state=all --method GET", "allow"),
        ])

    def test_guard_can_be_switched_off(self):
        self.check([("git push origin main", "allow")], env={"NORTHREPO_GUARD": "off"})

    def test_push_from_branch(self):
        self.check([
            ("git push", "allow"),
            ("git push -u origin HEAD", "allow"),
            ("git push origin main", "deny"),
            (f"git -C {self.on_main} push", "deny"),
        ], cwd=self.on_branch)

    def test_force_push(self):
        self.check([
            ("git push --force origin fix/1-x", "deny"),
            ("git push -f origin fix/1-x", "deny"),
            ("git push -uf origin fix/1-x", "deny"),
            ("git push origin +fix/1-x", "deny"),
            ("git push --force-with-lease origin fix/1-x", "deny"),
            ("git push --mirror", "deny"),
            ("git push --tags", "deny"),
        ], cwd=self.on_branch)

    def test_protected_branches_can_be_set(self):
        env = {"NORTHREPO_PROTECTED_BRANCHES": "develop"}
        self.check([("git push origin develop", "deny"), ("git push origin main", "allow")], env=env)

    def test_questions(self):
        self.check([
            ("gh pr merge 5 --merge", "ask"),
            ("gh api -X PUT repos/o/r/pulls/5/merge", "ask"),
            ('gh api -X PUT "repos/o/r/pulls/5/merge"', "ask"),
            ("gh issue create --title x", "ask"),
            ("gh api repos/o/r/issues -f title=x", "ask"),
            ("gh repo create o/r", "ask"),
            ("gh -R o/r pr merge 5", "ask"),
            ("gh pr -R o/r merge 5", "ask"),
            ("gh -R o/r issue create --title x", "ask"),
            ("git reset --hard HEAD~1", "ask"),
            ("git clean -fd", "ask"),
            ("git clean -nd", "allow"),
            ("gh pr view 5", "allow"),
            ("gh pr create --title x", "allow"),
            ("gh api repos/o/r/issues/5/comments -f body=x", "allow"),
            ("gh issue list", "allow"),
        ])

    def test_repo_delete(self):
        self.check([("gh repo delete o/r --yes", "deny"),
                    ("gh api repos/o/r -X DELETE", "deny"),
                    ("gh api -X DELETE repos/o/r/issues/comments/5", "allow")])

    def test_deny_wins_over_ask(self):
        self.check([("gh issue create --title x && git push origin main", "deny")])

    def test_nested_shell(self):
        self.check([
            ('bash -c "git push origin main"', "deny"),
            ("sh -c 'git push --force origin x'", "deny"),
            ('eval "git push origin main"', "deny"),
            ("bash -c \"bash -c 'git push origin main'\"", "deny"),
            ("bash <<EOF\ngit push origin main\nEOF", "deny"),
        ])

    def test_text_is_no_command(self):
        self.check([
            ("cat <<EOF\ngit push origin main\nEOF", "allow"),
            ('git commit -m "gh issue create und git push origin main"', "allow"),
            ("gh issue comment 9 --body \"Beispiel: bash -c 'git push origin main'\"", "allow"),
            ("cat > f <<'EOF'\ngh api -X PUT repos/o/r/pulls/9/merge\nEOF", "allow"),
        ])

    def test_other_tools_pass(self):
        self.assertEqual(self.run_hook({"tool_name": "Read", "tool_input": {}}), "allow")

    def test_own_error_asks(self):
        for data in ("{kaputt", "", "[1]"):
            with self.subTest(data=data):
                self.assertEqual(self.run_hook(data), "ask")


if __name__ == "__main__":
    unittest.main()
