# CSCI 3060U Phase 6: Integration and Delivery

Group: Qudsia Fawad, Diana Riyahi, Dhruv Thakar

Phase 6 joins **Front End A** (C++, `frontend_a/phase2/`, the Front End we switched to from the
client's options) to our **Back End** (Python, `backend/`). Two shell scripts drive them:

- `daily.sh` runs one day.
- `weekly.sh` runs five days in a row.

The two programs stay separate. Each one is started on its own and they share nothing except the
text files described in the project requirements.

| Deliverable | Location |
|---|---|
| Daily script, weekly script | `daily.sh`, `weekly.sh` |
| Session inputs for one Daily run (day 1) | `submission/daily_inputs/` |
| Merged Daily Transaction File of that run | `submission/merged_dtf.txt` |
| Accounts, available games, games collection after each day | `submission/day1/` … `submission/day5/` (also in `out/dayN/`) |
| Source and scripts zip | `submission/CSCI3060U_Phase6.zip` (built by `scripts/package_phase6.sh`) |
| All five days of session inputs | `days/day1/` … `days/day5/`, day 1 starting files in `days/initial/` |

Test results at delivery:

| Suite | Command | Result |
|---|---|---|
| Weekly integration check (15 end-of-day files compared with hand-checked expected files) | `bash scripts/check_weekly.sh` | 15/15 pass |
| Front End A requirements tests (147 existing + 10 new Account Manager tests) | `bash frontend_a/phase3/run_tests.sh` | 157/157 pass |
| Back End unit tests (Phase 5) | `python3 -m pytest backend_tests` | 69/69 pass |
| Original Front End tests (Phase 3, retired code, unchanged) | `bash scripts/run_tests.sh && bash scripts/validate_tests.sh` | 54/54 pass |

---

## (a) Integration Defect Report

Problems found while integrating Front End A with our Back End and building the scripts, in the
order we found them.

| # | Description | Cause | Component | Fix / Resolution |
|---|---|---|---|---|
| 1 | Phase 1 test TC08 (`create newuser` / `full-standard`) failed with "Error: invalid user type." when run through Front End A. | Our Phase 1 inputs type the user type as a word (`full-standard`, `buy-standard`, …). Front End A only accepts the two-letter codes `AA`, `AM`, `FS`, `BS`, `SS`. | FE (test inputs) | Front End A was not changed. Every reused Phase 1 input in `days/` uses the codes. One session (`days/day1/session1.txt`) still types `full-standard` on purpose, as an error case. |
| 2 | Phase 1 test TC37 (admin `addcredit`) failed with "Error: user does not exist." | The prompt order is different. Our Phase 1 input gives the username, then the amount. Front End A asks for the amount first, then (for admins and account managers) the username. | FE (test inputs) | Reused addcredit inputs now give amount then username (for example `days/day1/session5.txt`, `days/day2/session4.txt`). |
| 3 | When Front End A ran on our old `data/` files, `list` showed sellers as `eller1` and `elleradmin`. The Back End would have stopped with a fatal error on those same files. | Our original Front End used 25-character game names (48-character game lines, blank END credit). Front End A and the Back End both use the handout widths: 26-character game names, 49-character game lines and 42-character collection lines. | FE / BE (data files) | Made new day 1 starting files in `days/initial/` with the Phase 1 users and games in the 26/49/42 layout. Every line was checked for its exact length. `data/` is left as it was for the retired Front End's tests. |
| 4 | Running a day twice would double its transactions. | Front End A **appends** to its daily transaction file at each logout (so several sessions can share one file). | script | `daily.sh` deletes the day's earlier `dtf_*.txt`, merged file, logs and Back End outputs before it runs anything. |
| 5 | On Windows the merged file had mixed line endings: the session lines ended in CRLF, but the final `00` line and every Back End file ended in LF. | `FileManager::appendTransactions` opened the file in text mode, and the MinGW C++ runtime turns `\n` into `\r\n`. | FE | Changed one line in `frontend_a/phase2/src/FileManager.cpp`: the file is now opened with `std::ios::app \| std::ios::binary`, so every platform writes `\n`. All 157 Front End A tests still pass. The Back End already ignored `\r`, so no Back End change was needed. |
| 6 | The first draft of the day 1 and day 3 sessions printed extra "Error: invalid command." lines. | When Front End A rejects a field (for example a duplicate username), it stops the transaction at once and doesn't ask for the remaining fields. The leftover lines in our session file (`FS`, `10.00`, `5.00`) were then read as commands. | FE (test inputs) | Removed the leftover lines from `days/day1/session1.txt`, `days/day1/session2.txt` and `days/day3/session1.txt`. The only "invalid command" left is the deliberate one (`foo`, Phase 1 TC44). |
| 7 | Day 4: both `create dupuser` transactions were accepted by the Front End, in sessions 2 and 5. Day 5: two separate purchases by `exactbuyer` were both accepted, although together they cost more than the balance. | Every Front End session on a given day reads the same start-of-day files. A session can't see changes made by another session the same day; they only appear after the Back End runs. | FE / BE (by design) | Nothing to change: this is the batch design the handout describes, and the Back End is the safeguard. It rejected both transactions: `ERROR: Failed constraint (unique user name) …` (day 4) and `ERROR: Failed constraint (negative balance) …` (day 5). We kept both cases in the test data as evidence. |
| 8 | `make -C frontend_a/phase2` failed on our Windows machine: "Cannot create temporary file in C:\WINDOWS\: Permission denied". `python3` started the Microsoft Store stub instead of Python. | Local environment only: MSYS `make` passed the compiler a temporary folder it couldn't write to, and Windows has a `python3` alias that doesn't run Python. | script / environment | Built with `mingw32-make` (or `g++` directly; see the User Guide). `daily.sh` uses the first of `python3` and `python` that really is Python 3, and `PYTHON=...` can override it. This doesn't affect Linux. |

---

## (b) User Guide (for the TA)

### Requirements
- Bash (Linux or macOS; on Windows, Git Bash).
- A C++17 compiler (`g++`) and `make`.
- Python 3 (`pytest` only for the Back End unit tests).

All commands below are run from the repository root. The scripts are always started with `bash`, and
they start each other with `bash` too, so nothing depends on the executable permission that a zip file
or Windows may drop.

### Build
```sh
make -C frontend_a/phase2              # builds frontend_a/phase2/frontend
# without make:
g++ -std=c++17 -Wall -Wextra frontend_a/phase2/src/*.cpp -o frontend_a/phase2/frontend
```
The Back End is Python and needs no build.

### Run one day: `daily.sh`
```sh
bash daily.sh [-i] [-o OUT_DIR] DAY ACCOUNTS GAMES COLLECTION

bash daily.sh 1 days/initial/currentaccounts.txt days/initial/availablegames.txt days/initial/gamescollection.txt
```
- `DAY` is a day number `N` (sessions come from `days/dayN/session*.txt`) or any folder of
  `session*.txt` files.
- `ACCOUNTS GAMES COLLECTION` are the files the day starts from.
- `-o OUT_DIR` changes where the outputs go. The default is `out/dayN/` (or `out/<folder name>/`).
- `-i` is interactive mode: you type one session at the terminal (login … logout, then Ctrl-D),
  and it is used instead of the session files.

What it does, in order:
1. Runs the Front End once per session file, with the file as stdin.
2. Saves each session's Daily Transaction File as `dtf_sessionK.txt`.
3. Joins them into `merged_dtf.txt`, ending with an empty daily transaction file (a lone `00` line).
4. Runs the Back End on the merged file and the starting files.
5. Copies the Back End's three new files into the output folder.

It stops with a non-zero exit status and a `daily.sh: ERROR: …` message in any of these cases:
- an input file, the Front End or the Back End is missing;
- a session writes no transaction file (no logout);
- a transaction file doesn't end with `00`;
- the Back End reports a fatal error;
- an output file is missing or has no END line.

The Back End's failed-constraint `ERROR:` lines are shown and saved in `backend.log`, but they don't
stop the day.

### Run the week: `weekly.sh`
```sh
bash weekly.sh                 # day 1 starts from days/initial/
bash weekly.sh path/to/start   # or from another folder holding the three files
bash scripts/check_weekly.sh   # runs weekly.sh, then compares all 15 end-of-day files with days/expected/
```
`weekly.sh` calls `daily.sh` for days 1 to 5. Day N starts from the three files in `out/day(N-1)/`.

### Run each program on its own
```sh
# Front End: 4 files, commands on stdin (it appends to the transaction file at each logout)
frontend_a/phase2/frontend days/initial/currentaccounts.txt days/initial/availablegames.txt \
    days/initial/gamescollection.txt my_dtf.txt < days/day1/session1.txt

# Back End: 4 input files, then the 3 files to write
python3 backend/backend.py days/initial/currentaccounts.txt days/initial/availablegames.txt \
    days/initial/gamescollection.txt out/day1/merged_dtf.txt new_accounts.txt new_games.txt new_collection.txt
```

### Where the outputs go
| Path | Contents |
|---|---|
| `out/dayN/dtf_sessionK.txt` | Daily Transaction File of session K |
| `out/dayN/fe_sessionK.log` | Front End terminal output of session K |
| `out/dayN/merged_dtf.txt` | Merged Daily Transaction File |
| `out/dayN/backend.log` | Back End terminal output (failed constraints) |
| `out/dayN/backend/new_*.txt` | Back End output files as written |
| `out/dayN/currentaccounts.txt`, `availablegames.txt`, `gamescollection.txt` | end-of-day files (tomorrow's inputs) |
| `out/dayN/start/` | copies of the files the day started from |
| `submission/` | graded copies, refreshed by `bash scripts/package_phase6.sh` |

### Tests
```sh
bash scripts/check_weekly.sh            # Phase 6 integration check
bash frontend_a/phase3/run_tests.sh     # Front End A tests, including the new am_01 - am_10
python3 -m pytest backend_tests -q      # Back End unit tests
bash scripts/package_phase6.sh          # rebuilds submission/ and the zip, then tests the zip on its own
```

### The test data
Day 1 starts from `days/initial/`. These are the Phase 1 test users and games in the Front End A
format, plus an Account Manager called `acctmgr`. Each day's sessions build on what the earlier days
did. A change made on day N can only be seen from day N+1, because the Back End runs once a night.

| Day | What happens (session) | Changes visible in `out/dayN/` | Reused Phase 1 tests |
|---|---|---|---|
| 1 | Admin creates `newgamer` and `fifteencharuser` (s1). `seller1` lists Hollow Knight and Max Price Game (s2). `exactbuyer` buys TenDollarGame for all of their credit (s3). `buyer1` adds $100 (s4). The Account Manager creates `helper` and adds $50 to `buyer1` (s5). Admin deletes `delete1` (s6). | buyer1 650.00, seller1 510.00, exactbuyer 0.00, 3 new users, delete1 gone, 2 new games, exactbuyer owns TenDollarGame | TC03, 08, 10, 11, 12, 13, 15, 16, 17, 19, 20, 22, 30, 36, 40, 44 |
| 2 | `newgamer` adds $200 and buys Hollow Knight (s1). `fullgamer` lists Celeste and buys ExistingGame (s2). Admin adds exactly $1000 to `lowcredit` (s4). Search, list and listaccounts (s5). `fifteencharuser` adds $25 (s6). | newgamer 185.00, seller1 540.00, fullgamer 285.00, lowcredit 1005.00, Celeste for sale | TC25, 29, 31, 38, 39, 42, 43, 47-style search, 51 |
| 3 | `newgamer` lists Newgamer Quest (s1). Admin refunds $15 from `seller1` to `newgamer` (s2). `lowcredit` buys Celeste (listed day 2) (s3). `fullgamer` lists Fresh Game (s4). The Account Manager deletes `helper` and refunds $5 from `seller2` to `fifteencharuser` (s5). | newgamer 200.00, seller1 525.00, seller2 495.00, lowcredit 985.00, fullgamer 305.00, helper gone | TC18, 23, 24, 25, 32, 34 |
| 4 | `buyer1` buys Newgamer Quest (s1). Admin deletes `seller2`, creates `dupuser` and adds $20 to `exactbuyer` (s2). `newgamer` buys Fresh Game (s3). Admin refunds $10 from `newgamer` to `buyer1` (s4). The Account Manager also creates `dupuser` (s5), and the **Back End rejects it**. | buyer1 630.00, newgamer 215.00, fullgamer 310.00, exactbuyer 20.00, seller2 gone, dupuser FS | |
| 5 | `exactbuyer` buys ExistingGame (s1) and then Space Adventure in another session (s2); the Back End rejects the second (**negative balance**). `dupuser` lists Dup Game and adds $40 (s3). Admin deletes `newgamer` (s4). | exactbuyer 5.00, seller1 540.00, dupuser 40.00, newgamer, Newgamer Quest and newgamer's owned games gone | TC31 |

Error cases that are expected (Front End messages are in `out/dayN/fe_*.log`):
- duplicate and over-long usernames, a wrong user type;
- a price over the limit, an over-long game name, a duplicate game name, a non-numeric price;
- a command before login, an unknown command;
- the session credit limit, insufficient credit, a game already owned, buying a game listed this session;
- a permission denied for a standard user;
- Account Manager limits (can't create or delete admins, can't buy or sell);
- the two Back End constraint failures on days 4 and 5.

---

## (c) Assumptions (behaviour the client didn't clarify)

1. **Merged file layout.** We followed the handout: the merged file is every session's Daily
   Transaction File joined together, each still ending with its own `00` line, then an empty daily
   transaction file (one lone `00` line). The Back End treats `00` lines as no-ops and only requires
   that the file's last line is `00`.
2. **One session file is one Front End run.** It may contain several login/logout pairs, and each logout
   adds its own `00` line. A session file that never logs out produces no transaction file, and
   `daily.sh` treats that as an error, not as an empty session.
3. **Sessions on the same day are independent.** They all read the start-of-day files. Changes become
   visible the next day, after the Back End runs. The Back End is what catches conflicts between
   sessions (see defect 7).
4. **Buying doesn't remove a game from the Available Games File.** A game stays for sale and many users
   can buy a copy. Both programs already behave this way.
5. **Deleting a user** removes their account, every game they have for sale and (Back End) their game
   collection. Games other users bought from them stay in those users' collections.
6. **Transaction amounts.** New users start with $0.00. A `06` line carries the amount added, not the
   new balance. A `02` line carries the deleted user's balance, for the record only.
7. **The Back End doesn't repeat the Front End's checks** (game exists, already owned, $1000 per-session
   credit limit, game listed this session). It enforces the two Back End constraints (no negative
   balance, unique new usernames) and also skips transactions that name a user who doesn't exist.
8. **Failed constraints don't stop the day.** They are logged and that transaction is skipped. Only a
   fatal error (a bad input file) stops the Back End, and with it `daily.sh` and `weekly.sh`.
9. **END lines.** The handout leaves the END record's other fields "empty". Front End A and the Back End
   both write the money field as zeros (`END` + spaces + `000000.00` for accounts, `000.00` for games),
   so every line is still exactly 28, 49 or 42 characters. We kept that.
10. **Account Manager (AM)** works as Front End A implements the client's update: it has admin
    privileges, but can't buy, sell, or create or delete admin (`AA`) accounts. It may create other AM
    accounts.
11. **Line endings are LF** in every file passed between the programs. Input lines ending in `\r` are
    still accepted by both programs.
12. **The Back End never reads and writes the same file.** `daily.sh` copies the starting files into
    `out/dayN/start/` first, so running a day again (or `weekly.sh` passing yesterday's outputs) never
    overwrites a file that is still being read.
