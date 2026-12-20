#!/usr/bin/env bash
#
# Changelog check.
#
# Checks CHANGELOG.md against the rule "Versionierung" in CLAUDE.md:
#   a. CHANGELOG.md exists and has the section "Unveröffentlicht".
#   b. Every version heading has the form "## X.Y.Z — TT.MM.JJJJ".
#   c. Every tag v* is listed as a version, and the newest version is not
#      older than the newest tag. It may be exactly one version ahead while
#      the tag is still pending. Without any tag this is fine.
#   d. If the branch changes files against origin/main, CHANGELOG.md must be
#      changed as well.
#
# Prints "ok" and exits 0 if everything matches, otherwise prints one message
# per error and exits 1.
#
#   bash scripts/check-changelog.sh
#
# CHANGELOG_FILE overrides the file to check, REPO_DIR the repository.

set -uo pipefail

REPO_DIR=${REPO_DIR:-$(git -C "$(dirname "$0")" rev-parse --show-toplevel)} || {
  echo "Fehler: kein Git-Repository gefunden." >&2
  exit 1
}
CHANGELOG_FILE=${CHANGELOG_FILE:-$REPO_DIR/CHANGELOG.md}

errors=0
fail() {
  echo "Fehler: $1" >&2
  errors=$((errors + 1))
}

semver_re='[0-9]+\.[0-9]+\.[0-9]+'
heading_re="^## ${semver_re} — [0-9]{2}\.[0-9]{2}\.[0-9]{4}$"

# Compares two versions X.Y.Z numerically; prints -1, 0 or 1.
compare_versions() {
  local IFS=.
  local -a a b
  read -r -a a <<<"$1"
  read -r -a b <<<"$2"
  local i
  for i in 0 1 2; do
    if ((10#${a[i]} > 10#${b[i]})); then
      echo 1
      return
    elif ((10#${a[i]} < 10#${b[i]})); then
      echo -1
      return
    fi
  done
  echo 0
}

# Is $1 exactly one version ahead of $2 (next patch, minor or major)?
is_next_version() {
  local IFS=.
  local -a n t
  read -r -a n <<<"$1"
  read -r -a t <<<"$2"
  ((10#${n[0]} == 10#${t[0]} + 1 && 10#${n[1]} == 0 && 10#${n[2]} == 0)) && return 0
  ((10#${n[0]} == 10#${t[0]} && 10#${n[1]} == 10#${t[1]} + 1 && 10#${n[2]} == 0)) && return 0
  ((10#${n[0]} == 10#${t[0]} && 10#${n[1]} == 10#${t[1]} && 10#${n[2]} == 10#${t[2]} + 1)) && return 0
  return 1
}

# a. File and section "Unveröffentlicht"
versions=()
if [[ ! -f "$CHANGELOG_FILE" ]]; then
  fail "CHANGELOG.md fehlt ($CHANGELOG_FILE)."
else
  if ! grep -qE '^## Unveröffentlicht[[:space:]]*$' "$CHANGELOG_FILE"; then
    fail "CHANGELOG.md hat keinen Abschnitt \"## Unveröffentlicht\"."
  fi

  # b. Heading form. Every "## " heading except "Unveröffentlicht" is a version.
  while IFS= read -r line; do
    [[ $line == "## Unveröffentlicht"* ]] && continue
    if [[ $line =~ $heading_re ]]; then
      versions+=("$(grep -oE "$semver_re" <<<"$line" | head -n 1)")
    else
      fail "Versionsüberschrift hat nicht die Form \"## X.Y.Z — TT.MM.JJJJ\": $line"
    fi
  done < <(grep -E '^## ' "$CHANGELOG_FILE")
fi

# c. Tags against versions
tags=$(git -C "$REPO_DIR" tag --list 'v*') || fail "Tags konnten nicht gelesen werden."
newest_tag=""
while IFS= read -r tag; do
  [[ -z $tag ]] && continue
  if [[ ! $tag =~ ^v(${semver_re})$ ]]; then
    fail "Tag $tag ist kein SemVer-Tag (vX.Y.Z)."
    continue
  fi
  number=${tag#v}
  found=0
  for v in "${versions[@]}"; do
    [[ $v == "$number" ]] && found=1
  done
  ((found)) || fail "Tag $tag steht nicht als Version $number im Changelog."
  if [[ -z $newest_tag || $(compare_versions "$number" "$newest_tag") == 1 ]]; then
    newest_tag=$number
  fi
done <<<"$tags"

if [[ -n $newest_tag ]]; then
  if ((${#versions[@]} == 0)); then
    fail "Der Changelog enthält keine Version, jüngster Tag ist v$newest_tag."
  else
    newest_version=${versions[0]}
    for v in "${versions[@]}"; do
      [[ $(compare_versions "$v" "$newest_version") == 1 ]] && newest_version=$v
    done
    cmp=$(compare_versions "$newest_version" "$newest_tag")
    if [[ $cmp == -1 ]]; then
      fail "Jüngste Version im Changelog ($newest_version) ist älter als der jüngste Tag v$newest_tag."
    elif [[ $cmp == 1 ]] && ! is_next_version "$newest_version" "$newest_tag"; then
      fail "Jüngste Version im Changelog ($newest_version) ist dem Tag v$newest_tag um mehr als eine Version voraus."
    fi
  fi
fi

# d. Changed files need a changed changelog
if git -C "$REPO_DIR" rev-parse --verify --quiet origin/main >/dev/null; then
  if ! changed=$(git -C "$REPO_DIR" diff --name-only origin/main HEAD); then
    fail "Änderungen gegenüber origin/main konnten nicht gelesen werden."
  else
    # Uncommitted and untracked files count as changes of the branch as well.
    changed+=$'\n'$(git -C "$REPO_DIR" diff --name-only HEAD)
    changed+=$'\n'$(git -C "$REPO_DIR" ls-files --others --exclude-standard)
    if grep -qE '[^[:space:]]' <<<"$changed" && ! grep -qxF 'CHANGELOG.md' <<<"$changed"; then
      fail "Der Branch ändert Dateien gegenüber origin/main, aber nicht CHANGELOG.md."
    fi
  fi
else
  fail "origin/main ist nicht vorhanden (git fetch origin)."
fi

if ((errors > 0)); then
  exit 1
fi
echo "ok"
