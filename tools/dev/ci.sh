#!/bin/bash
# ci.sh : how the Windows test of the newest commit on GitHub stands. Details: gh api repos/minimick50/Tidelight/check-runs/<id>/annotations
. "$(dirname "$0")/env.sh"; SHA=${1:-$(git -C $R rev-parse origin/main)}
gh api "repos/minimick50/Tidelight/commits/$SHA/check-runs?per_page=50" --jq '.check_runs[] | [.id, .status, (.conclusion // "-"), .name] | @tsv' | sort -k4
