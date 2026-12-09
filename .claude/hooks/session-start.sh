#!/usr/bin/env bash
# SessionStart hook: give Claude the repo's current state, so it never starts from a stale picture.
# Whatever this prints is added to the session's context.
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0

echo "## sigro-data state at session start"
echo "- Branch: $(git branch --show-current 2>/dev/null || echo '?')"
echo "- Courses: $(find . -mindepth 1 -maxdepth 1 -type d ! -name '.*' ! -name scripts | wc -l | tr -d ' ') folders"
changes=$(git status --short 2>/dev/null | head -20)
if [ -n "$changes" ]; then
  echo "- Uncommitted changes:"
  echo "$changes" | sed 's/^/    /'
else
  echo "- Working tree clean"
fi
echo "- Recent commits:"
git log --oneline -5 2>/dev/null | sed 's/^/    /'

if [ "$(git config --get core.hooksPath)" != ".githooks" ]; then
  echo "- WARNING: git hooks are not enabled in this clone. Tell Firman to run: git config core.hooksPath .githooks"
fi
if [ "$(git branch --show-current 2>/dev/null)" = "main" ]; then
  echo "- You are on main: create a branch before committing (git switch -c <scope>/<topic>)."
fi
exit 0
