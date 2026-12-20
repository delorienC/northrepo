#!/usr/bin/env bash
# Start hook of the plugin ai-compass, for sessions and for its agents.
#   SessionStart:  puts the rules into the context and names the paths.
#   SubagentStart: gives an agent of this plugin its duties from AGENTEN.md,
#                  because agents do not see the context of the session start.
#
# Your own version wins: if ~/.claude/ai-compass/REGELN.md or AGENTEN.md
# exists, it is used instead of the file in the plugin and survives updates.
set -u
command -v python3 >/dev/null 2>&1 || exit 0
root="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
exec python3 "$root/.claude-plugin/start_context.py" "$root"
