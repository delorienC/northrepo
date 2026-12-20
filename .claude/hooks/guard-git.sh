#!/usr/bin/env bash
#
# PreToolUse guard of Northrepo. It looks at every Bash command before Claude
# Code runs it and keeps the Git rules from REGELN.md:
#   deny  push to a protected branch, force pushes, --mirror, --all, --tags,
#         deleting a repository
#   ask   merging a pull request, opening an issue, creating a repository,
#         git reset --hard, git clean, and a push that cannot be read clearly
#         (variables, patterns, aliases, xargs)
#
# Protected branches: main and master. Other names: set NORTHREPO_PROTECTED_BRANCHES,
# for example "main,develop". NORTHREPO_GUARD=off switches the guard off; the
# start of every session then says so.
#
# The checks stand in guard_git.py next to this file. Output is a
# permissionDecision JSON or nothing; the exit code is always 0. If the guard
# itself fails, it asks instead of staying silent.
#
# This guard supports working discipline. It is not a security boundary: it
# does not see commands inside scripts, stored aliases, quoted $(...) or other
# languages.

set -uo pipefail

ask() {
  printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"ask","permissionDecisionReason":"Northrepo: Der Git-Waechter konnte den Befehl nicht pruefen (%s). Bitte selbst pruefen."}}' "$1"
  exit 0
}

command -v python3 >/dev/null 2>&1 || ask "python3 fehlt"
out="$(python3 "${BASH_SOURCE[0]%/*}/guard_git.py" 2>/dev/null)" || ask "eigener Fehler"
printf '%s' "$out"
exit 0
