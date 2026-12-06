# CSCI 3060U – Generative AI Use Disclosure (Phase 6)

Student Name: Dhruv Thakar

AI Tool: Claude Code (Anthropic), Model: Claude Opus 5.5

Period Covered: December 6, 2026

## 1. Overview of Phase 6 AI Assistance

Claude was used as an assistant during Phase 6 (Integration and Delivery). It was used to:

- audit the repository (Front End A, the Back End, the file formats and our Phase 1 tests) before any work started, and report what it found for us to confirm;
- verify the integration of Front End A with our Back End by running the five-day weekly run and checking every output file's line widths, END lines, balances, ownership and available games;
- run the final tests (weekly integration check 15/15, Front End A tests 157/157, Back End unit tests 69/69, original Front End tests 54/54);
- find and fix bugs found during integration, and record each one in the Integration Defect Report;
- draft the daily.sh and weekly.sh scripts, the five days of transaction session inputs, the new Account Manager tests, the packaging script, and the first drafts of the Phase 6 report and README section.

The students made every design decision, reviewed all of the AI's work, and committed it to GitHub themselves.

## 2. Tasks Completed with AI Assistance

| Task | What the AI did | Student review / decision |
|---|---|---|
| Auditing the repository | Read Front End A, the Back End, the project handout and the Phase 1 tests, and summarized the build steps, command-line arguments, file formats and likely integration problems. Then it stopped and waited for our confirmation. | Confirmed Front End A as the new Front End, chose to follow the handout for the 00 lines in the merged file, chose to adapt the Phase 1 inputs, and approved the .gitignore exception. |
| Daily and weekly scripts | Wrote daily.sh (Front End per session, merged file, Back End, copy outputs, fail loudly) and weekly.sh (calls daily.sh for days 1-5, chaining each day's outputs). | Reviewed the scripts against the Phase 6 handout and checked that the two programs stay separate. |
| Test data | Built the day 1 starting files and 27 transaction sessions over five days, reusing about 30 Phase 1 tests and including valid transactions and error cases. | Reviewed that state carries across days as intended. |
| Verifying the integration | Ran weekly.sh and checked every output line's width, the END lines and every balance, ownership and game listing against values traced by hand. Also tested daily.sh's failure paths and interactive mode. | Checked the end-of-day files and the expected results. |
| Fixing bugs | Found and fixed integration bugs: Front End A wrote CRLF line endings on Windows (one-line fix in FileManager.cpp), Phase 1 inputs used the wrong user type words and addcredit prompt order, the old data files used the wrong game name width, and some session files had stray lines. Each is logged in the Integration Defect Report. | Reviewed each fix and the defect log. |
| Running final tests and adding tests | Ran every test suite after the changes. Added 10 Account Manager tests to Front End A's suite and a weekly integration check (scripts/check_weekly.sh). | Reviewed the new tests' expected outputs. |
| Documentation and packaging | Drafted docs/phase6_report.md (defect report, TA user guide, assumptions) and the README section, and wrote scripts/package_phase6.sh, which fills submission/ and builds and tests the zip. | Reviewed and edited the report before submission. |

## 3. What the AI Did Not Do

- It did not make the design decisions listed above; it asked and the students decided.
- It did not change the Back End code; the only Front End A source change is the one-line line-ending fix in FileManager.cpp.
- It did not commit, push or submit anything; the students reviewed and committed all work.
