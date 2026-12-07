#!/usr/bin/env bash
# =============================================================================
# package_phase6.sh - builds the Phase 6 deliverables.
#
# CSCI 3060U Phase 6 - Qudsia Fawad, Diana Riyahi, Dhruv Thakar
#
# Usage:  bash scripts/package_phase6.sh      (Front End must already be built)
#
# 1. runs weekly.sh, so every output comes from the current code;
# 2. fills submission/ with the graded files:
#      submission/daily_inputs/   the session inputs of one Daily run (day 1)
#      submission/merged_dtf.txt  that run's Merged Daily Transaction File
#      submission/dayN/           accounts, available games and games collection after day N
# 3. zips the Front End and Back End source and the scripts (plus the session
#    inputs, so the scripts can run from the zip) into submission/CSCI3060U_Phase6.zip;
# 4. unzips into a temporary folder, builds the Front End there and runs
#    weekly.sh, so the zip is known to work on its own.
# =============================================================================
set -euo pipefail

repo_root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$repo_root"

bash ./weekly.sh > /dev/null

rm -rf submission/daily_inputs submission/merged_dtf.txt submission/day[1-5]
mkdir -p submission/daily_inputs
cp days/day1/session*.txt submission/daily_inputs/
cp out/day1/merged_dtf.txt submission/merged_dtf.txt
for day in 1 2 3 4 5; do
    mkdir -p "submission/day$day"
    cp "out/day$day"/{currentaccounts,availablegames,gamescollection}.txt "submission/day$day/"
done

zip_file="submission/CSCI3060U_Phase6.zip"
rm -f "$zip_file"
zip -rq "$zip_file" daily.sh weekly.sh scripts/check_weekly.sh \
    frontend_a/phase2/Makefile frontend_a/phase2/src/*.cpp frontend_a/phase2/src/*.h \
    backend/*.py days -x '*__pycache__*'

check_dir="$(mktemp -d)"
trap 'rm -rf "$check_dir"' EXIT
unzip -q "$zip_file" -d "$check_dir"
"${CXX:-g++}" -std=c++17 "$check_dir"/frontend_a/phase2/src/*.cpp -o "$check_dir/frontend_a/phase2/frontend"
(cd "$check_dir" && bash scripts/check_weekly.sh > /dev/null) || { echo "zip check FAILED"; exit 1; }

echo "Created $zip_file and submission/{daily_inputs,merged_dtf.txt,day1..day5} (zip check passed)"
