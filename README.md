# CSCI-3060U_Project

Games Distribution System: a console Front End written in C++ for CSCI 3060U (Fall 2026).

Group: Qudsia Fawad, Diana Riyahi, Dhruv Thakar

## Status

Phase 3 (Front End requirements testing) is complete. All transactions are implemented,
including the client's SEARCH update. All 54 tests and 21 supplemental checks pass.
See the [Phase 3 report](docs/Phase3_Report.md) (also as `.docx`/`.pdf` in `docs/`),
which contains the run instructions and the full [failure log](docs/Phase3_Failure_Log.md).

Phase 4 (Back End rapid prototype): our original Front End has been replaced by
**Front End A** (`frontend_a/`), and the first version of the Python Back End is in
`backend/`. See the [Phase 4 design document](docs/Phase4_Design_Document.md) (also as
`.docx`/`.pdf` in `docs/`).

Phase 5 (Back End unit testing): white box pytest tests for every Back End method
(statement coverage) plus full path coverage of `TransactionProcessor._buy_game`, in
`backend_tests/`. The six failures found in the Phase 4 Back End are fixed; all 69 tests
pass. See the [Phase 5 failure log](docs/Phase5_Failure_Log.md) and the test report in
`docs/phase5/`.

Phase 6 (integration and delivery): `daily.sh` and `weekly.sh` run Front End A and the Back End
together over five days of transaction sessions. See [Phase 6: build and run](#phase-6-build-and-run)
below and the [Phase 6 report](docs/phase6_report.md) (integration defect log, TA user guide,
assumptions).

## Phase 6: build and run

```sh
make -C frontend_a/phase2        # build the Front End (or: g++ -std=c++17 frontend_a/phase2/src/*.cpp -o frontend_a/phase2/frontend)

# One day: run every days/day1/session*.txt through the Front End, merge the
# transaction files, run the Back End; outputs go to out/day1/
bash daily.sh 1 days/initial/currentaccounts.txt days/initial/availablegames.txt days/initial/gamescollection.txt
bash daily.sh -i 1 ...              # interactive: type one session live instead
bash daily.sh -o OUT_DIR some/folder ACCOUNTS GAMES COLLECTION   # any folder of session*.txt files

bash weekly.sh                      # days 1-5, each starting from the previous day's out/dayN/ files
bash scripts/check_weekly.sh     # weekly.sh + compare all end-of-day files with days/expected/
bash scripts/package_phase6.sh   # refresh submission/ (graded files) and build submission/CSCI3060U_Phase6.zip
```

| Path | What it is |
|---|---|
| `days/initial/` | day 1 starting accounts, available games and games collection files |
| `days/dayN/session*.txt` | the transaction sessions for day N (one Front End run each) |
| `days/expected/dayN/` | hand-checked end-of-day files used by `check_weekly.sh` |
| `out/dayN/` | per-session transaction files and logs, `merged_dtf.txt`, `backend.log`, and the day's new `currentaccounts.txt`, `availablegames.txt`, `gamescollection.txt` |
| `submission/` | graded copies: `daily_inputs/`, `merged_dtf.txt`, `day1/` ... `day5/` |

## Layout

```text
daily.sh, weekly.sh  Phase 6 daily and weekly run scripts
days/, out/     Phase 6 session inputs and daily/weekly outputs
docs/ai_usage/  Markdown copies of every phase's AI usage disclosure (originals: Phase*_AI_*.docx)
backend/        Phase 4 Back End (Python), with sample input and output files in sample/
backend_tests/  Phase 5 pytest unit tests for the Back End (run from the repository root)
frontend_a/     Phase 4 replacement Front End (Front End A): phase2/ has its source and
                Makefile, phase3/ has its test suite and scripts
src/, include/  our original (Phase 1-3) Front End source code and headers
data/           shared input files used by every test
inputs/         one transaction input file per test (TC01.txt ... TC54.txt)
expected/       expected terminal output (.out) and daily transaction file (.etf) per test
outputs/        actual outputs from the latest test run, plus test_history.log
scripts/        run_tests.sh, validate_tests.sh, supplemental_tests.py, package_submission.sh
tests/          TEST_CATALOG.md: what each test is for
docs/           Phase 4 design document, Phase 5 failure log and report (phase5/), Phase 3 report
                and failure log, Phase 2 design documents
archive/        saved outputs of Phase 3 test iterations 1-6 (earlier test harness)
Project_Docs/   project handout and phase assignments
```

## Build and run

Requires a C++17 compiler and Bash (Linux, macOS, or Git Bash on Windows).

```sh
mkdir -p build
g++ -std=c++17 -Wall -Wextra -Iinclude src/*.cpp -o build/games-distribution
build/games-distribution data/currentaccounts.txt data/availablegames.txt \
    data/gamescollection.txt transout.atf
```

Arguments: Current User Accounts File, Available Games File, Games Collection File, and the
daily transaction file to write at each logout. Commands are read from standard input; to
replay a saved test, redirect it in: `... outputs/TC01.atf < inputs/TC01.txt`.

## Phase 4: Front End A and the Back End

```sh
# Build and run Front End A (needs g++ and make)
make -C frontend_a/phase2
bash frontend_a/phase3/run_tests.sh     # runs Front End A's own test suite

# Run the Back End (Python 3): 4 input files, then 3 output files
python backend/backend.py backend/sample/old_accounts.txt backend/sample/old_games.txt \
    backend/sample/old_collection.txt backend/sample/merged_transactions.txt \
    new_accounts.txt new_games.txt new_collection.txt
```

The Back End's input files are the previous day's accounts, games and collection files plus
the Merged Daily Transaction File (every Front End daily transaction file joined together,
ending with a `00` line). It writes the three new files and prints `ERROR: ...` lines for
failed constraints. Full details are in the Phase 4 design document.

## Test (Phase 5, Back End unit tests)

```sh
python3 -m pytest backend_tests -v     # needs pytest; 69 tests
```

In PyCharm, open the repository root, set the default test runner to pytest (Settings >
Tools > Python Integrated Tools), and run the `backend_tests` directory. The test report is
`docs/phase5/Phase5_Test_Report.pdf`; `TestBuyGamePaths` is the path coverage suite.

## Test (Phase 3, original Front End)

```sh
bash scripts/run_tests.sh        # compile and run every test into outputs/
bash scripts/validate_tests.sh   # diff outputs/ against expected/, print PASS/FAIL
python3 scripts/supplemental_tests.py --label my-run   # optional extra checks
```

## Submission zips

```sh
bash scripts/package_phase4.sh       # Phase 4: creates submission/CSCI3060U_Phase4_BackEnd.zip (.py files + sample inputs)
bash scripts/package_phase5.sh       # Phase 5: creates submission/CSCI3060U_Phase5_BackEnd_and_Tests.zip (Back End + tests), then runs the tests from the unzipped copy
bash scripts/package_submission.sh   # Phase 3: creates submission/CSCI3060U_Phase3.zip
```

For Phase 4, submit `docs/Phase4_Design_Document.pdf` and the Back End zip separately on Canvas.

For Phase 5, submit `docs/phase5/Phase5_Test_Report.pdf` and the Phase 5 zip separately on Canvas.
