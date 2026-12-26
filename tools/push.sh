#!/bin/bash
# push.sh "<message>"   commit the clone and push it to main.
# The history on GitHub is for changes to the game's code, words and settings. Everything heavy (the build in PLAY/, pictures, sound,
# fonts, the numbers in data/) is never part of it: that sits in one commit of its own at the very end, and every push replaces it, so
# there is one copy of each, the newest, and the repository does not grow. Models are only in PLAY/Tidelight_models.pck, Tidelight_islands.pck and Tidelight_shores.pck (setup.sh takes them out); the paintings and drawings are in Tidelight_pictures.pck and in art/.
R=${TL_REPO:-/home/user/tidelight-repo}; TITLE="The newest build of the game"; set -e
HEAVY=(PLAY testpack art design audio fonts data blender/world.json blender/levels.json)
cd $R; git fetch -q origin main; WAS=$(git rev-parse origin/main)
big=$(find . -path ./.git -prune -o -type f -size +99000000c -print); [ -z "$big" ] || { echo "over 100 MB, which GitHub does not take: $big"; exit 1; }
[ "$(git rev-parse HEAD)" = "$WAS" ] || { echo "the clone and GitHub are not at the same commit: sort that out first"; exit 1; }
trailer() { printf '\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01E9KUeD5Xu1QYwTg9dhr69X\n'; }
# lift the old build commit off, leaving its files where they are
[ "$(git log -1 --format=%s)" != "$TITLE" ] || git reset -q --soft HEAD~1
git reset -q
git add -A . $(printf ":!%s " "${HEAVY[@]}")
git diff --cached --quiet || { printf '%s\n' "$1"; trailer; } | git commit -q -F -
git add -A; { printf '%s\n\nPLAY is what players download. The rest is what it is made from.\n' "$TITLE"; trailer; } | git commit -q -F -
[ -z "$(git log --format='%ae %ce' | grep -vE '^(noreply@anthropic.com|[0-9]+\+minimick50@users.noreply.github.com) (noreply@anthropic.com|noreply@github.com)$')" ] || { echo "a commit carries some other e-mail address"; exit 1; }
git push -q --force-with-lease=main:$WAS origin HEAD:main
git fetch -q origin main; git status -sb | head -1; git log --oneline | head -3
# let go of the build that was replaced
git reflog expire --expire=now --all; git gc -q --prune=now; du -sh .git | cut -f1
