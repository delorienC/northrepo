"""Builds the context for sitzungsstart.sh. Reads the hook payload from stdin."""

import json
import os
import pathlib
import sys

DUTIES = "## Pflichten aller Agenten"


def guard_notice():
    """Says so if the guard is off or its branches were changed.

    A project can set both in its own settings, so nobody should miss it.
    """
    if os.environ.get("NORTHREPO_GUARD", "").lower() == "off":
        return "Northrepo: Der Git-Wächter ist AUS (NORTHREPO_GUARD=off). Pushes auf main werden nicht gesperrt."
    branches = os.environ.get("NORTHREPO_PROTECTED_BRANCHES")
    if branches:
        return f"Northrepo: Der Git-Wächter schützt nur diese Branches: {branches}"
    return ""


def pick(root, name):
    own = pathlib.Path.home() / ".claude" / "northrepo" / name
    return own if own.is_file() else root / name


def section(text, heading):
    """The section with this heading, up to the next one of the same level."""
    _, found, rest = text.partition(heading + "\n")
    return found + rest.split("\n## ")[0].rstrip() if found else ""


def build(root, payload):
    rules, agents = pick(root, "REGELN.md"), pick(root, "AGENTEN.md")
    paths = (f"Regeln: {rules}\nAgenten und ihre Pflichten: {agents}\n"
             f"Ausführliche Regeln (regeln/): {root / 'regeln'}\n"
             f"Skripte (scripts/): {root / 'scripts'}\n")
    if payload.get("hook_event_name") == "SubagentStart":
        if not str(payload.get("agent_type", "")).startswith("northrepo:"):
            return ""
        return paths + "\n" + section(agents.read_text(encoding="utf-8"), DUTIES)
    return ("# Northrepo ist aktiv\n\n" + paths
            + "Die Agenten heißen hier northrepo:<name>. Die CLAUDE.md des Projekts "
              "geht diesen Regeln vor.\n\n" + rules.read_text(encoding="utf-8"))


def main():
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        payload = {}
    text = build(pathlib.Path(sys.argv[1]), payload)
    if text:
        event = payload.get("hook_event_name") or "SessionStart"
        notice = guard_notice() if event == "SessionStart" else ""
        if notice:
            text = notice + "\n\n" + text
        out = {"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}
        if notice:
            out["systemMessage"] = notice
        print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
