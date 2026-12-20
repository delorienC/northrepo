#!/usr/bin/env bash
#
# Shell check.
#
# Checks every shell script tracked in Git (scripts/*.sh, the guard
# .claude/hooks/guard-git.sh and any other *.sh):
#   a. bash -n: the script parses.
#   b. shellcheck: no findings. Settings for the whole repo stand in
#      .shellcheckrc; a single exception is marked in the script with
#      "# shellcheck disable=SCxxxx" and a comment that says why.
#
# Prints "ok" and exits 0 if everything is clean, otherwise prints the
# findings and exits 1. Without shellcheck it exits 2 and says how to get it.
#
#   bash scripts/check-shell.sh
#
# REPO_DIR overrides the repository, SHELLCHECK the shellcheck binary.

set -uo pipefail

REPO_DIR=${REPO_DIR:-$(git -C "$(dirname "$0")" rev-parse --show-toplevel)} || {
  echo "Fehler: kein Git-Repository gefunden." >&2
  exit 1
}
SHELLCHECK=${SHELLCHECK:-shellcheck}

if ! command -v "$SHELLCHECK" >/dev/null 2>&1; then
  echo "Fehler: shellcheck fehlt. Installieren mit 'sudo apt install shellcheck'" \
       "oder ohne sudo mit 'pipx install shellcheck-py'." >&2
  exit 2
fi

mapfile -t FILES < <(git -C "$REPO_DIR" ls-files '*.sh')
if [ "${#FILES[@]}" -eq 0 ]; then
  echo "Fehler: keine Shell-Skripte gefunden." >&2
  exit 1
fi

cd "$REPO_DIR" || exit 1
errors=0
for f in "${FILES[@]}"; do
  bash -n "$f" || { echo "Fehler: $f ist kein gültiges Bash (bash -n)."; errors=$((errors + 1)); }
done
"$SHELLCHECK" -x "${FILES[@]}" || errors=$((errors + 1))

if [ "$errors" -gt 0 ]; then
  exit 1
fi
echo "ok"
