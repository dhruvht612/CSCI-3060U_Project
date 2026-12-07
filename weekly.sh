#!/usr/bin/env bash
# =============================================================================
# weekly.sh - runs five days of the Games Distribution System (CSCI 3060U Phase 6).
#
# Calls daily.sh once per day (days 1-5), each day with its own sessions in
# days/dayN/. Day 1 starts from the files in INITIAL_DIR; day N starts from the
# accounts, available games and games collection files that day N-1 produced.
#
# Usage:   ./weekly.sh [INITIAL_DIR]       (default: days/initial)
#
# INITIAL_DIR must hold currentaccounts.txt, availablegames.txt, gamescollection.txt.
# After each day, out/dayN/ holds that day's new accounts, available games and
# games collection files (daily.sh copies them there); weekly.sh checks they exist.
# Stops with a non-zero exit at the first day that fails.
# =============================================================================
set -euo pipefail

repo_root="$(cd "$(dirname "$0")" && pwd)"
state_dir="${1:-$repo_root/days/initial}"
DAYS=5
STATE_FILES=(currentaccounts.txt availablegames.txt gamescollection.txt)

for day in $(seq 1 "$DAYS"); do
    for file in "${STATE_FILES[@]}"; do
        [ -f "$state_dir/$file" ] || { echo "weekly.sh: ERROR: missing $state_dir/$file" >&2; exit 1; }
    done

    bash "$repo_root/daily.sh" "$day" "$state_dir/currentaccounts.txt" \
        "$state_dir/availablegames.txt" "$state_dir/gamescollection.txt" \
        || { echo "weekly.sh: ERROR: day $day failed, stopping" >&2; exit 1; }

    # Today's outputs are tomorrow's inputs
    state_dir="$repo_root/out/day$day"
    for file in "${STATE_FILES[@]}"; do
        [ -f "$state_dir/$file" ] || { echo "weekly.sh: ERROR: day $day did not produce $file" >&2; exit 1; }
    done
done

echo "=== Week complete: end-of-day files in out/day1 ... out/day$DAYS"
