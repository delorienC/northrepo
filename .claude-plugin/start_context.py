"""Builds the context for sitzungsstart.sh. Reads the hook payload from stdin."""

import json
import pathlib
import sys

DUTIES = "## Pflichten aller Agenten"


def pick(root, name):
    own = pathlib.Path.home() / ".claude" / "ai-compass" / name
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
        if not str(payload.get("agent_type", "")).startswith("ai-compass:"):
            return ""
        return paths + "\n" + section(agents.read_text(encoding="utf-8"), DUTIES)
    return ("# AI Compass ist aktiv\n\n" + paths
            + "Die Agenten heißen hier ai-compass:<name>. Die CLAUDE.md des Projekts "
              "geht diesen Regeln vor.\n\n" + rules.read_text(encoding="utf-8"))


def main():
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        payload = {}
    text = build(pathlib.Path(sys.argv[1]), payload)
    if text:
        event = payload.get("hook_event_name") or "SessionStart"
        print(json.dumps({"hookSpecificOutput": {"hookEventName": event,
                          "additionalContext": text}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
