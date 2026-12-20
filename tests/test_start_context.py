"""Tests for the start hook .claude-plugin/sitzungsstart.sh."""

import json
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
HOOK = ROOT / ".claude-plugin" / "sitzungsstart.sh"


class StartContextTest(unittest.TestCase):
    def setUp(self):
        self.home = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.home)

    def run_hook(self, **payload):
        env = dict(os.environ, HOME=str(self.home), CLAUDE_PLUGIN_ROOT=str(ROOT))
        r = subprocess.run(["bash", str(HOOK)], input=json.dumps(payload), env=env,
                           capture_output=True, text=True, check=True)
        return json.loads(r.stdout)["hookSpecificOutput"] if r.stdout.strip() else None

    def test_session_gets_the_rules(self):
        out = self.run_hook(hook_event_name="SessionStart")
        self.assertEqual(out["hookEventName"], "SessionStart")
        self.assertIn("Der Mensch hat das letzte Wort", out["additionalContext"])

    def test_own_rules_win(self):
        own = self.home / ".claude" / "ai-compass"
        own.mkdir(parents=True)
        (own / "REGELN.md").write_text("Meine Regel", encoding="utf-8")
        text = self.run_hook(hook_event_name="SessionStart")["additionalContext"]
        self.assertIn("Meine Regel", text)
        self.assertNotIn("Der Mensch hat das letzte Wort", text)

    def test_agent_gets_only_its_duties(self):
        out = self.run_hook(hook_event_name="SubagentStart", agent_type="ai-compass:mara")
        self.assertEqual(out["hookEventName"], "SubagentStart")
        self.assertIn("Nur empfehlen", out["additionalContext"])
        self.assertNotIn("## Besprechung", out["additionalContext"])

    def test_foreign_agent_gets_nothing(self):
        self.assertIsNone(self.run_hook(hook_event_name="SubagentStart", agent_type="Explore"))


if __name__ == "__main__":
    unittest.main()
