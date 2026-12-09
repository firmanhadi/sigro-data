#!/usr/bin/env python3
"""Stop hook: Claude may not finish while scripts/check.py fails.

On failure it returns {"decision": "block"} with the problems, so Claude keeps working on them.
After 3 blocked stops in a row in one session it lets Claude stop (so an unfixable problem cannot
loop forever) and shows a warning instead; the pre-push hook and CI still refuse the change.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

MAX_BLOCKS = 3
PROJECT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())


def main() -> int:
    data = json.load(sys.stdin)
    counter = Path(tempfile.gettempdir()) / f"sigro-stop-{data.get('session_id', 'none')}.count"
    res = subprocess.run([sys.executable, "scripts/check.py"], cwd=PROJECT, capture_output=True, text=True)
    if res.returncode == 0:
        counter.unlink(missing_ok=True)
        return 0

    blocks = int(counter.read_text()) + 1 if counter.exists() else 1
    report = (res.stdout + res.stderr).strip()[-3000:]
    if blocks > MAX_BLOCKS:
        counter.unlink(missing_ok=True)
        print(json.dumps({"systemMessage": f"scripts/check.py still fails after {MAX_BLOCKS} attempts; "
                                           f"the work is NOT done.\n{report}"}))
        return 0
    counter.write_text(str(blocks))
    print(json.dumps({
        "decision": "block",
        "reason": f"Not done yet: scripts/check.py fails (attempt {blocks}/{MAX_BLOCKS}). Fix these, then "
                  f"run `python3 scripts/check.py` again. Do not edit the check to make it pass.\n\n{report}",
    }))
    return 0


if __name__ == "__main__":
    sys.exit(main())
