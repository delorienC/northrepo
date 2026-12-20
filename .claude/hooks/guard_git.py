"""Checks behind guard-git.sh. Reads the PreToolUse payload from stdin."""

import json
import os
import re
import subprocess
import sys

SEPARATOR = re.compile(r"&&|\|\||[;|\n&]")
GIT = r"(?:^|[\s(/`])git(?:\s+-[Cc]\s+\S+|\s+--[\w-]+(?:=\S+)?)*\s+"
HEREDOC = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?")
SHELL_HEREDOC = re.compile(r"(?<![\w.-])(?:ba|da|k|z)?sh\s*<<-?\s*['\"]?(\w+)['\"]?")
QUOTED = r"(?:'([^']*)'|\"((?:[^\"\\]|\\.)*)\")"
NESTED = re.compile(r"(?:\b(?:ba|da|k|z)?sh\s+(?:-\w+\s+)*-\w*c\s+|\beval\s+)\$?" + QUOTED, re.S)
MASK = "\x01"
UNCLEAR_TARGET = re.compile(r"[$`*?\[\]{}\\" + MASK + "]")
VARIABLE_PUSH = re.compile(
    r"(?:^|\s)(?:\$\{?\w+\}?|\$\([^)]*\bgit\b[^)]*\)|`[^`]*\bgit\b[^`]*`)(?:\s+-\S+(?:\s+[^\s-]\S*)?)*\s+push\b")
UNCLEAR = "Der Befehl ist nicht eindeutig lesbar. Nur bestaetigen, wenn er nicht auf einen geschuetzten Branch pusht."
GH = r"\bgh(?:\s+-\S+(?:\s+[\w./-]+)?)*\s+"
GH_FLAGS = r"(?:\s+-\S+(?:\s+[\w./-]+)?)*\s+"
API_READ = re.compile(r"(?:-X|--method)[\s=]*GET\b", re.I)
API_WRITE = re.compile(
    r"(?:-X|--method)[\s=]*(?:POST|PUT|PATCH|DELETE)|\s-[fF]\b|--field|--raw-field|--input", re.I)


def heredoc_end(text, tag):
    return re.search(r"(?m)^\s*" + re.escape(tag) + r"\s*$", text)


def strip_heredocs(text):
    while True:
        found = HEREDOC.search(text)
        if not found:
            return text
        line_end = text.find("\n", found.end())
        head = text[found.end():] if line_end < 0 else text[found.end():line_end]
        rest = "" if line_end < 0 else text[line_end:]
        end = heredoc_end(rest, found.group(1))
        text = text[:found.start()] + " " + head + (rest[end.end():] if end else "")


def mask_quotes(text, keep_words):
    """Hides quoted text, so a commit message never counts as a command.

    keep_words keeps short quoted words such as "main" or "HEAD:main" and
    drops empty quotes, as the shell does: ma""in is main.
    """
    def replace(match):
        inner = match.group(1) if match.group(1) is not None else match.group(2)
        if keep_words and re.fullmatch(r"[\w./:+~$={}-]*", inner):
            return inner
        return (MASK if keep_words else "Q") * len(match.group(0))
    return re.sub(QUOTED, replace, text, flags=re.S)


def readable(text):
    """The command as the shell reads it: quotes resolved, m\\ain is main."""
    visible = mask_quotes(strip_heredocs(text), keep_words=True)
    visible = re.sub(r"\\([^\s;|&])", r"\1", visible)
    return re.sub(r"(?m)(^|\s)#.*$", "", visible)


def is_hidden_push(part, text):
    """A push whose command word is a variable, an alias or fed by xargs."""
    if re.search(r"\bgit\b.*\salias\.", part) and re.search(r"-c\s", part):
        return True
    if re.search(r"\bxargs\b.*\bgit\b.*\bpush\b", part) or re.search(GIT + r"\$", part):
        return True
    if VARIABLE_PUSH.search(part):
        return True
    first = re.match(r"\s*\$\{?(\w+)\}?(?:\s|$)", part)
    return bool(first and re.search(
        r"\b" + first.group(1) + r"=['\"]?[^;\n]*\bgit\b[^;\n]*\bpush\b", text))


def nested_commands(text, depth=0):
    """Commands handed to a shell: bash -c "...", eval "...", bash <<EOF."""
    if depth > 3:
        return []
    found = []
    for doc in SHELL_HEREDOC.finditer(text):
        rest = text[doc.end():]
        end = heredoc_end(rest, doc.group(1))
        found.append(rest[:end.start()] if end else rest)
    plain = strip_heredocs(text)
    masked = mask_quotes(plain, keep_words=False)
    for match in NESTED.finditer(plain):
        if len(masked) == len(plain) and masked[match.start()] == "Q" != plain[match.start()]:
            continue
        inner = match.group(1)
        found.append(inner if inner is not None else re.sub(r"\\([\"\\$`])", r"\1", match.group(2)))
    return found + [c for f in found for c in nested_commands(f, depth + 1)]


def current_branch(part, before, cwd):
    """Branch the command runs on, or "" if it cannot be told.

    Looks at an earlier switch or checkout in the same command, then at the
    folder: -C, an earlier cd, or cwd.
    """
    if "--git-dir" in part or "--work-tree" in part:
        return ""
    for found in reversed(re.findall(GIT + r"(?:switch|checkout)((?:[ \t]+[^\s;&|]+)+)", before)):
        words = found.split()
        names = [w for w in words if not w.startswith("-")]
        if names and "--" not in words:
            return names[0]
    paths = (re.findall(r"\s-C\s+(\S+)", part)
             or re.findall(r"(?:^|[;&|(\n]\s*)(?:cd|pushd)\s+([^\s;&|]+)", before)[-1:])
    folder = os.path.join(cwd, *[os.path.expanduser(os.path.expandvars(p)) for p in paths])
    result = subprocess.run(["git", "-C", folder, "symbolic-ref", "--short", "HEAD"],
                            capture_output=True, text=True, timeout=5)
    return result.stdout.strip()


def check_push(part, before, cwd, protected):
    args = re.split(GIT + r"push\b", part, maxsplit=1)[1].replace(")", " ").split()
    args = [a for a in args if not re.match(r"\d*[<>]", a)]
    if any(a.startswith(("--force", "--mirror", "--all", "--tags")) or re.fullmatch(r"-\w*f\w*", a)
           for a in args):
        return "deny", "Force-, Mirror-, All- und Tag-Pushes sind gesperrt."
    refs = [a for a in args if not a.startswith("-")][1:]
    if any(r.startswith("+") for r in refs):
        return "deny", "Force-, Mirror-, All- und Tag-Pushes sind gesperrt."
    targets = [re.sub(r"^(?:refs/)?heads/", "", r.split(":")[-1]) for r in refs] or ["HEAD"]
    targets = [current_branch(part, before, cwd) if t in ("HEAD", "@") else t for t in targets]
    for target in targets:
        if target in protected:
            return "deny", f"Kein Push auf {target}. Jede Aenderung laeuft ueber Branch und Pull Request."
    if any(not t or UNCLEAR_TARGET.search(t) for t in targets):
        return "ask", "Der Ziel-Branch ist nicht erkennbar. Nur bestaetigen, wenn er nicht geschuetzt ist."
    return None


def check_command(text, cwd, protected):
    """Returns all decisions for one command line as (kind, reason)."""
    visible = readable(text)
    position = 0
    for part in SEPARATOR.split(visible):
        start = visible.find(part, position)
        position = start + len(part)
        if re.match(r"\s*(?:echo|printf)\b", part) and not re.search(r"\$\(|`", part):
            continue
        if is_hidden_push(part, text):
            yield "ask", UNCLEAR
        if re.search(GIT + r"push\b", part):
            decision = check_push(part, visible[:start], cwd, protected)
            if decision:
                yield decision
        if re.search(GH + "repo" + GH_FLAGS + r"delete\b", part):
            yield "deny", "Repositories werden nicht von Claude geloescht."
        if re.search(GH + "pr" + GH_FLAGS + r"merge\b", part):
            yield "ask", "Einen Pull Request mergen? Das entscheidest du."
        if re.search(GH + "repo" + GH_FLAGS + r"create\b", part):
            yield "ask", "Ein neues Repository anlegen?"
        if re.search(GH + "issue" + GH_FLAGS + r"create\b", part):
            yield "ask", "Ein neues Issue anlegen? Neue Issues gibt es nur auf deine Anweisung."
        if re.search(GIT + r"reset\s.*--hard\b", part):
            yield "ask", "git reset --hard verwirft ungesicherte Arbeit."
        if re.search(GIT + r"clean\b", part) and not re.search(r"\s(?:-\w*n|--dry-run)", part):
            yield "ask", "git clean loescht Dateien, die nicht in Git stehen."
    yield from check_api(strip_heredocs(text))


def check_api(text):
    """gh api is checked with quoted text, because the path is often quoted."""
    masked = mask_quotes(text, keep_words=False)
    if not re.search(r"\bgh\s+api\b", masked):
        return
    for part in re.split(r"&&|\|\||;", text):
        if not re.search(r"\bgh\s+api\b", part):
            continue
        if re.search(r"createIssue\b|mergePullRequest\b", part):
            yield "ask", "Issue anlegen oder Pull Request mergen? Das entscheidest du."
        if API_READ.search(part) or not API_WRITE.search(part):
            continue
        if re.search(r"\bDELETE\b", part, re.I) and re.search(r"repos/[^/\s]+/[^/\s\"']+(?:[\s\"']|$)", part):
            yield "deny", "Repositories werden nicht von Claude geloescht."
        if re.search(r"repos/[^/\s]+/[^/\s]+/(?:pulls/\d+/merge|merges)\b", part):
            yield "ask", "Einen Pull Request mergen? Das entscheidest du."
        if re.search(r"repos/[^/\s]+/[^/\s]+/issues(?![/\w])", part):
            yield "ask", "Ein neues Issue anlegen? Neue Issues gibt es nur auf deine Anweisung."
        if re.search(r"repos/[^/\s]+/[^/\s]+/git/refs", part):
            yield "ask", "Einen Branch oder Tag direkt ueber die Schnittstelle aendern?"


def main():
    if os.environ.get("NORTHREPO_GUARD", "").lower() == "off":
        return
    payload = json.load(sys.stdin)
    if payload.get("tool_name") != "Bash":
        return
    command = (payload.get("tool_input", {}).get("command") or "").replace("\\\n", " ")
    cwd = payload.get("cwd") or os.getcwd()
    names = os.environ.get("NORTHREPO_PROTECTED_BRANCHES") or "main,master"
    protected = {n.strip() for n in names.split(",") if n.strip()}
    decisions = [d for text in [command] + nested_commands(command)
                 for d in check_command(text, cwd, protected)]
    if not decisions:
        return
    kind, reason = next((d for d in decisions if d[0] == "deny"), decisions[0])
    json.dump({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": kind,
        "permissionDecisionReason": "Northrepo: " + reason,
    }}, sys.stdout)


if __name__ == "__main__":
    main()
