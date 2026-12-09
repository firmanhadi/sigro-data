---
name: update-harness
description: Change or debug the sigro-data Claude Code harness - CLAUDE.md rules, scripts/check.py checks, .claude hooks and permissions, git hooks, CI. Use when a new repo convention appears, a check is wrong (false alarm or missed problem), a hook misbehaves, or Firman asks to tighten or relax a rule.
---

# Update the harness

The harness is: `CLAUDE.md` (rules), `scripts/check.py` (what "done" means), `.claude/settings.json`
(permissions + hook wiring), `.claude/hooks/*` (guards, session context, Stop gate), `.githooks/*`
(commit-msg, pre-push), `.github/workflows/check.yml` (CI). Edits to all of these except `CLAUDE.md`
trigger an approval prompt on purpose.

## When a check fails and you think the check is wrong

1. Reproduce: `python3 scripts/check.py`. Read the exact message and the file it names.
2. Decide honestly which is wrong: the repo or the rule. A rule is wrong only if it contradicts a real,
   intended convention already used across the repo (show at least two existing examples).
3. If the repo is wrong, fix the repo. Stop here.
4. If the rule is wrong, tell Firman what you want to change and why, with the examples, before editing.

## Making a rule change

1. Put the rule where it can be enforced, in this order of preference:
   a check in `scripts/check.py` (runs every turn, before push and in CI) >
   a guard in `.claude/hooks/` (blocks an action) > a line in `CLAUDE.md` (guidance only).
2. Keep `CLAUDE.md` short. One line per rule; delete rules that a check now enforces in detail.
3. Test the change both ways: make a scratch copy that breaks the rule and confirm the check reports it,
   then confirm the real repo still passes:
   ```bash
   tmp=$(mktemp -d) && git worktree add -q "$tmp" HEAD && cp scripts/check.py "$tmp/scripts/"
   # break the rule inside "$tmp", then:
   (cd "$tmp" && python3 scripts/check.py); git worktree remove --force "$tmp"
   python3 scripts/check.py
   ```
4. For a hook, feed it a sample event:
   `echo '{"tool_input":{"command":"git push --force"}}' | python3 .claude/hooks/guard_bash.py; echo $?`
   (exit 2 = blocked).
5. Commit with scope `harness:` and explain the reason in the body.

## Debugging a hook that misbehaves

- Run it by hand with a sample event as above; hooks read JSON on stdin, block with exit 2 + stderr, or
  print JSON (`permissionDecision`, `decision: "block"`).
- `/hooks` in Claude Code shows what is registered; `claude --debug` shows each hook run and its output.
- The Stop hook stores its retry counter in the temp folder as `sigro-stop-<session>.count`; delete it to reset.
- Git hooks not running? `git config core.hooksPath` must print `.githooks`, and the files must be executable.
