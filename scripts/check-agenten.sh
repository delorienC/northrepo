#!/usr/bin/env bash
#
# Agent duties check.
#
# The duties of all agents stand once in AGENTEN.md, section
# "Pflichten aller Agenten". This script checks that nobody loses the link:
#   a. AGENTEN.md has the section "## Pflichten aller Agenten".
#   b. Every agent file .claude/agents/*.md points to that section.
#   c. Every start script in scripts/ that calls agents ("Subagent" in its
#      task text) names the section there as well.
#   d. The plugin manifest .claude-plugin/plugin.json lists exactly the agent
#      files in .claude/agents/ (Claude Code needs single files, not a folder).
#
# Prints "ok" and exits 0 if everything matches, otherwise prints one message
# per error and exits 1.
#
#   bash scripts/check-agenten.sh
#
# REPO_DIR overrides the repository.

set -uo pipefail

REPO_DIR=${REPO_DIR:-$(git -C "$(dirname "$0")" rev-parse --show-toplevel)} || {
  echo "Fehler: kein Git-Repository gefunden." >&2
  exit 1
}

SECTION="Pflichten aller Agenten"
errors=0
fail() {
  echo "Fehler: $*"
  errors=$((errors + 1))
}

grep -qx "## $SECTION" "$REPO_DIR/AGENTEN.md" 2>/dev/null \
  || fail "AGENTEN.md hat keinen Abschnitt „$SECTION“."

shopt -s nullglob
agents=("$REPO_DIR"/.claude/agents/*.md)
[ ${#agents[@]} -gt 0 ] || fail "keine Agentendatei unter .claude/agents/ gefunden."
for f in "${agents[@]}"; do
  grep -q "Abschnitt „$SECTION“" "$f" \
    || fail "${f#"$REPO_DIR"/} verweist nicht auf den Abschnitt „$SECTION“ in AGENTEN.md."
done

for f in "$REPO_DIR"/scripts/*.sh; do
  grep -q "Subagent" "$f" || continue
  grep -q "$SECTION" "$f" \
    || fail "${f#"$REPO_DIR"/} startet Agenten, nennt aber den Abschnitt „$SECTION“ nicht."
done

manifest="$REPO_DIR/.claude-plugin/plugin.json"
if [ -f "$manifest" ]; then
  while IFS= read -r line; do
    [ -n "$line" ] && fail "$line"
  done < <(python3 - "$REPO_DIR" <<'PY2'
import json, pathlib, sys
repo = pathlib.Path(sys.argv[1])
listed = set(json.loads((repo / ".claude-plugin/plugin.json").read_text(encoding="utf-8")).get("agents", []))
present = {f"./.claude/agents/{p.name}" for p in (repo / ".claude/agents").glob("*.md")}
for f in sorted(present - listed):
    print(f"{f[2:]} fehlt in .claude-plugin/plugin.json (agents).")
for f in sorted(listed - present):
    print(f".claude-plugin/plugin.json nennt {f[2:]}, die Datei gibt es nicht.")
PY2
)
fi

if [ "$errors" -gt 0 ]; then
  exit 1
fi
echo "ok"
