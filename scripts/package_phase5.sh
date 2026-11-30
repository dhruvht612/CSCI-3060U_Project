#!/usr/bin/env bash
# =============================================================================
# package_phase5.sh - builds the Phase 5 Canvas zip: the Back End's Python
# source code plus the pytest unit tests (and nothing from the Front End).
#
# CSCI 3060U Phase 5 - Qudsia Fawad, Diana Riyahi, Dhruv Thakar
#
# Usage:  bash scripts/package_phase5.sh
# Output: submission/CSCI3060U_Phase5_BackEnd_and_Tests.zip  (submission/ is git-ignored)
#
# After zipping, the script unpacks the zip into a temporary folder and runs the
# tests from that copy, so the zip is known to work on its own.
# The test report (docs/phase5/Phase5_Test_Report.pdf) is submitted separately.
# =============================================================================
set -eu

repo_root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$repo_root"

mkdir -p submission
zip_file="submission/CSCI3060U_Phase5_BackEnd_and_Tests.zip"
rm -f "$zip_file"

zip -rq "$zip_file" backend/*.py backend_tests/*.py -x '*__pycache__*'

check_dir="$(mktemp -d)"
trap 'rm -rf "$check_dir"' EXIT
unzip -q "$zip_file" -d "$check_dir"
(cd "$check_dir" && python3 -m pytest backend_tests -q -p no:cacheprovider)

echo "Created $zip_file"
