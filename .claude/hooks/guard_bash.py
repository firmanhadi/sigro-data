#!/usr/bin/env python3
"""PreToolUse hook (Bash): block commands that can destroy work, frozen releases or the safety checks.

Exit code 2 blocks the command and shows stderr to Claude, which then has to find another way
or ask Firman. Everything else exits 0 and goes on to the normal permission rules in settings.json.
"""
import json
import os
import re
import shlex
import sys

PROJECT = os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())
TMP_ROOTS = [os.path.realpath(p) for p in {"/tmp", "/private/tmp", os.environ.get("TMPDIR", "/tmp")}]

RULES = [
    (r"\bgit\s+push\b.*(\s--force\b|\s--force-with-lease\b|\s-[a-zA-Z]*f\b|\s\+\S)",
     "force-pushing rewrites shared history. Push a new commit instead, or ask Firman."),
    (r"\bgit\s+push\b.*(\s|:)(main|master)(\s|$)",
     "never push to main directly. Push your branch and let Firman merge it."),
    (r"--no-verify\b|\bcore\.hooksPath\s*=?\s*/dev/null|-c\s+core\.hooksPath",
     "skipping git hooks bypasses the repo checks. Fix what the hook reports instead."),
    (r"\bgit\s+reset\s+--hard\b|\bgit\s+clean\s+-[a-zA-Z]*f|\bgit\s+checkout\s+--\s+\.|\bgit\s+restore\s+\.",
     "this throws away uncommitted work. Ask Firman before discarding changes."),
    (r"\bgh\s+release\s+(delete|edit)\b|\bgh\s+release\s+upload\b.*--clobber",
     "released data is frozen (course videos depend on it). Publish a new -v<N> release instead; "
     "Firman does release changes himself."),
    (r"\b(curl|wget)\b[^|]*\|\s*(sudo\s+)?(ba|z|da)?sh\b",
     "piping a download into a shell runs unreviewed code. Download it, read it, then decide."),
    (r"\bchmod\s+-R\s+777\b|\bsudo\b",
     "no sudo or world-writable permissions in this repo."),
    (r"(\bcat|\bless|\bmore|\bhead|\btail|\bsource|(^|[;&|]\s*)\.)\s+[^|;&'\"]*\.env\b(?!\.example)",
     "do not read .env files; credentials stay out of the conversation."),
]


def recursive_rm_targets(command: str):
    """Yield the targets of every `rm -r`/`rm -rf` in a (possibly compound) command."""
    for part in re.split(r"&&|\|\||;|\||\n", command):
        try:
            words = shlex.split(part)
        except ValueError:
            words = part.split()
        while words and ("=" in words[0] or words[0] in {"sudo", "command", "xargs", "env"}):
            words = words[1:]
        if not words or os.path.basename(words[0]) != "rm":
            continue
        flags = [w for w in words[1:] if w.startswith("-")]
        if any(f in ("--recursive",) or (not f.startswith("--") and "r" in f.lower()) for f in flags):
            yield [w for w in words[1:] if not w.startswith("-")]


def safe_rm_target(t: str) -> bool:
    if t in {"", ".", "..", "*", "~", "/", ".git"} or t.startswith(("~", "$", "..")) or "*" in t.split("/")[0]:
        return False
    full = os.path.realpath(os.path.join(PROJECT, os.path.expanduser(t)))
    if any(full == r or full.startswith(r + os.sep) for r in TMP_ROOTS):
        return True
    inside = full.startswith(PROJECT + os.sep)
    return inside and not (full == os.path.join(PROJECT, ".git") or full.startswith(os.path.join(PROJECT, ".git") + os.sep))


def main() -> int:
    data = json.load(sys.stdin)
    command = data.get("tool_input", {}).get("command", "")
    for pattern, why in RULES:
        if re.search(pattern, command):
            print(f"Blocked by .claude/hooks/guard_bash.py: {why}", file=sys.stderr)
            return 2
    for targets in recursive_rm_targets(command):
        bad = [t for t in targets if not safe_rm_target(t)] or ([] if targets else ["(no target)"])
        if bad:
            print("Blocked by .claude/hooks/guard_bash.py: recursive rm is only allowed on named paths inside "
                  f"this repo (not .git) or under a temp folder. Refused target(s): {', '.join(bad)}",
                  file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
