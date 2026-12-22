#!/bin/bash
# push.sh "<message>"   commit the source in the clone and push it to main.
# The built files (PLAY/ and models/*.glb) are never part of the history: they sit in one commit of their own at the very
# end, and every push replaces it, so the repository holds one build and does not grow.
R=${TL_REPO:-/home/user/tidelight-repo}; TITLE="The newest build of the game"; set -e
cd $R; git fetch -q origin main; WAS=$(git rev-parse origin/main)
[ "$(git rev-parse HEAD)" = "$WAS" ] || { echo "the clone and GitHub are not at the same commit: sort that out first"; exit 1; }
trailer() { printf '\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01E9KUeD5Xu1QYwTg9dhr69X\n'; }
# lift the old build commit off, leaving its files where they are
[ "$(git log -1 --format=%s)" != "$TITLE" ] || git reset -q --soft HEAD~1
git reset -q
git add -A . ':!PLAY' ':!models/*.glb'
git diff --cached --quiet || { printf '%s\n' "$1"; trailer; } | git commit -q -F -
git add -A; { printf '%s\n\nPLAY is what players download. models/*.glb is what the scripts in blender/ make.\n' "$TITLE"; trailer; } | git commit -q -F -
[ -z "$(git log --format='%ae %ce' | grep -vE '^(noreply@anthropic.com|[0-9]+\+minimick50@users.noreply.github.com) (noreply@anthropic.com|noreply@github.com)$')" ] || { echo "a commit carries some other e-mail address"; exit 1; }
git push -q --force-with-lease=main:$WAS origin HEAD:main
git fetch -q origin main; git status -sb | head -1; git log --oneline | head -3
# let go of the build that was replaced
git reflog expire --expire=now --all; git gc -q --prune=now; du -sh .git | cut -f1
