#!/usr/bin/env bash
#
# All checks in one command.
#
# Runs every check of the repo, one after the other, and keeps going when one
# fails, so a single run shows every problem:
#   1. Shell:      scripts/check-shell.sh (bash -n and shellcheck)
#   2. Tests:      python3 -m unittest discover -s tests (guard tests)
#   3. Agenten:    scripts/check-agenten.sh (link to the agent duties)
#   4. Changelog:  scripts/check-changelog.sh (CHANGELOG.md)
#
# Run this before every pull request.
#
# Prints the output of every failed check and a summary line per check.
# Exits 0 if all checks pass, otherwise 1.
#
#   bash scripts/check.sh
#
# REPO_DIR overrides the repository, PYTHON the Python binary.

set -uo pipefail

REPO_DIR=${REPO_DIR:-$(git -C "$(dirname "$0")" rev-parse --show-toplevel)} || {
  echo "Fehler: kein Git-Repository gefunden." >&2
  exit 1
}
PYTHON=${PYTHON:-python3}
export REPO_DIR

cd "$REPO_DIR" || exit 1

names=()
results=()
failed=0

# run <name> <command...>: runs one check, shows its output only on failure.
run() {
  local name=$1 out rc
  shift
  out=$("$@" 2>&1)
  rc=$?
  names+=("$name")
  if [ "$rc" -eq 0 ]; then
    results+=("ok")
  else
    results+=("Fehler (Code $rc)")
    failed=$((failed + 1))
    echo "== $name: Fehler"
    printf '%s\n\n' "$out"
  fi
}

run "Shell (bash -n, shellcheck)" bash scripts/check-shell.sh
run "Tests (tests/)" "$PYTHON" -m unittest discover -s tests
run "Agenten (Pflichten)" bash scripts/check-agenten.sh
run "Changelog" bash scripts/check-changelog.sh

for i in "${!names[@]}"; do
  printf '%-30s %s\n' "${names[$i]}" "${results[$i]}"
done

if [ "$failed" -gt 0 ]; then
  echo "Fehler: $failed von ${#names[@]} Prüfungen nicht bestanden."
  exit 1
fi
echo "ok"
