"""Tests for scripts/check.sh.

check.sh runs every check of the repo. The tests build a throwaway Git repo
with stand-in checks that pass or fail on demand, so they never call the
real checks (and never call this test again). They need bash, git and
python3.

    python3 -m unittest discover -s tests -v
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = os.path.join(ROOT, "scripts", "check.sh")
BASH = shutil.which("bash") or "/bin/bash"

SCRIPTS = ("check-shell.sh", "check-agenten.sh", "check-changelog.sh")
PASSING_TEST = "import unittest\n\nclass T(unittest.TestCase):\n    def test_ok(self):\n        pass\n"
FAILING_TEST = "import unittest\n\nclass T(unittest.TestCase):\n    def test_fail(self):\n        self.fail('kaputt')\n"


class CheckAllTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(os.path.join(self.repo, "scripts"))
        os.makedirs(os.path.join(self.repo, "tests"))
        subprocess.run(["git", "-C", self.repo, "init", "-q"], check=True)
        for name in SCRIPTS:
            self.stub(name, 0)
        self.write("tests/test_stub.py", PASSING_TEST)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def write(self, name, text):
        with open(os.path.join(self.repo, name), "w", encoding="utf-8") as f:
            f.write(text)

    def stub(self, name, code):
        self.write("scripts/" + name, f"echo 'Meldung von {name}'\nexit {code}\n")

    def run_check(self):
        env = dict(os.environ, REPO_DIR=self.repo, PYTHON=sys.executable)
        return subprocess.run([BASH, CHECK], env=env, capture_output=True, text=True)

    def test_all_pass(self):
        r = self.run_check()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(r.stdout.rstrip().endswith("ok"))
        self.assertNotIn("Meldung von", r.stdout)

    def test_each_failing_script_fails_and_shows_output(self):
        for name in SCRIPTS:
            with self.subTest(name=name):
                self.stub(name, 1)
                r = self.run_check()
                self.assertEqual(r.returncode, 1)
                self.assertIn(f"Meldung von {name}", r.stdout)
                self.assertIn("1 von 4 Prüfungen", r.stdout)
                self.stub(name, 0)

    def test_failing_unit_test_fails(self):
        self.write("tests/test_stub.py", FAILING_TEST)
        r = self.run_check()
        self.assertEqual(r.returncode, 1)
        self.assertIn("kaputt", r.stdout)

    def test_keeps_going_after_failure(self):
        self.stub("check-shell.sh", 1)
        self.stub("check-changelog.sh", 2)
        r = self.run_check()
        self.assertEqual(r.returncode, 1)
        self.assertIn("Meldung von check-shell.sh", r.stdout)
        self.assertIn("Meldung von check-changelog.sh", r.stdout)
        self.assertIn("Fehler (Code 2)", r.stdout)
        self.assertIn("2 von 4 Prüfungen", r.stdout)


if __name__ == "__main__":
    unittest.main()
