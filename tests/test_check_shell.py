"""Tests for scripts/check-shell.sh.

The check runs bash -n and shellcheck over every tracked *.sh. The tests
build throwaway Git repos, so they need bash, git and python3. Cases that
need shellcheck itself are skipped when it is not installed; the bash -n
cases use a stand-in that always passes.

    python3 -m unittest discover -s tests -v
"""

import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = os.path.join(ROOT, "scripts", "check-shell.sh")
BASH = shutil.which("bash") or "/bin/bash"
SHELLCHECK = os.environ.get("SHELLCHECK") or shutil.which("shellcheck")
TRUE = shutil.which("true") or "/bin/true"


def run_check(repo, shellcheck):
    env = dict(os.environ, REPO_DIR=repo, SHELLCHECK=shellcheck)
    return subprocess.run([BASH, CHECK], env=env, capture_output=True, text=True)


class CheckShellTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(self.repo)
        subprocess.run(["git", "-C", self.repo, "init", "-q"], check=True)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def add(self, name, text):
        path = os.path.join(self.repo, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf8") as f:
            f.write(text)
        subprocess.run(["git", "-C", self.repo, "add", name], check=True)

    def test_clean_script_passes(self):
        self.add("scripts/a.sh", '#!/usr/bin/env bash\necho "ok"\n')
        r = run_check(self.repo, TRUE)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("ok", r.stdout)

    def test_syntax_error_fails(self):
        self.add("scripts/a.sh", "#!/usr/bin/env bash\nif true; then\n")
        r = run_check(self.repo, TRUE)
        self.assertEqual(r.returncode, 1)
        self.assertIn("scripts/a.sh", r.stdout)

    def test_hook_is_checked(self):
        self.add(".claude/hooks/guard.sh", "#!/usr/bin/env bash\nfi\n")
        r = run_check(self.repo, TRUE)
        self.assertEqual(r.returncode, 1)
        self.assertIn(".claude/hooks/guard.sh", r.stdout)

    def test_missing_shellcheck_exits_2(self):
        self.add("scripts/a.sh", '#!/usr/bin/env bash\necho "ok"\n')
        r = run_check(self.repo, os.path.join(self.tmp, "kein-shellcheck"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("shellcheck fehlt", r.stderr)

    @unittest.skipUnless(SHELLCHECK, "shellcheck nicht installiert")
    def test_shellcheck_finding_fails(self):
        self.add("scripts/a.sh", '#!/usr/bin/env bash\nx="a b"\nls $x\n')
        r = run_check(self.repo, SHELLCHECK)
        self.assertEqual(r.returncode, 1)
        self.assertIn("SC2086", r.stdout)

    @unittest.skipUnless(SHELLCHECK, "shellcheck nicht installiert")
    def test_repo_is_clean(self):
        r = run_check(ROOT, SHELLCHECK)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
