#!/usr/bin/env python3
"""PreToolUse hook (Edit/Write/MultiEdit/NotebookEdit).

- Blocks edits to frozen released data (`*/data/raw/*`), `.env` files and `.zip` packages.
- Asks Firman before any change to the harness itself (checks, hooks, settings, git hooks), so the
  agent cannot quietly weaken the checks that are supposed to stop it.
"""
import json
import os
import re
import sys

PROJECT = os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())

BLOCK = [
    (r"(^|/)data/raw/",
     "released course data is frozen: the numbers in the videos come from it. "
     "Put changed data in a new release `<folder>-v<N>` and describe the change in the course README."),
    (r"(^|/)\.env(\.[^/]*)?$(?<!\.example)", "credentials files are never edited by the agent."),
    (r"\.zip$", "zip packages live in GitHub Releases, not in the repo."),
]
ASK = re.compile(r"^(scripts/check\.py|\.claude/settings(\.local)?\.json|\.claude/hooks/|\.githooks/|\.github/workflows/)")


def main() -> int:
    tool_input = json.load(sys.stdin).get("tool_input", {})
    path = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
    rel = os.path.relpath(os.path.realpath(os.path.join(PROJECT, path)), PROJECT).replace(os.sep, "/")
    for pattern, why in BLOCK:
        if re.search(pattern, rel):
            print(f"Blocked by .claude/hooks/guard_edit.py ({rel}): {why}", file=sys.stderr)
            return 2
    if ASK.match(rel):
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": f"{rel} is part of the harness. Changing it changes what the agent is "
                                        "allowed to do or what counts as done; approve only if intended.",
        }}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
