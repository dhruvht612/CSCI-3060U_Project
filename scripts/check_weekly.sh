#!/usr/bin/env bash
# check_weekly.sh - Phase 6 integration test: runs weekly.sh, then compares each
# day's accounts, available games and games collection files in out/dayN/
# against the hand-checked expected files in days/expected/dayN/.
# Usage: bash scripts/check_weekly.sh      Exit 0 if all 15 files match.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1

bash ./weekly.sh > /dev/null || { echo "FAIL: weekly.sh exited non-zero"; exit 1; }
failed=0
for day in 1 2 3 4 5; do
    for file in currentaccounts.txt availablegames.txt gamescollection.txt; do
        if diff "days/expected/day$day/$file" "out/day$day/$file" > /dev/null; then
            echo "PASS day$day $file"
        else
            echo "FAIL day$day $file"; diff "days/expected/day$day/$file" "out/day$day/$file"; failed=1
        fi
    done
done
exit $failed
