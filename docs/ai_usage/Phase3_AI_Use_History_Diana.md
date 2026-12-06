# CSCI 3060U – Generative AI Use Disclosure (Phase 3)

**Student Name:** Diana Riyahi (GitHub: dianaRiyahi)

**AI Tool:** Claude Code (Anthropic), Model: Claude Opus 5.5 (Windows Desktop App)

**Period Covered:** November 3, 2026 – November 4, 2026

### 1. Overview of Phase 3 AI Assistance

Claude Code was used as an interactive C++ development assistant to implement the client's **SEARCH** **requirement change** using Test-Driven Development (TDD) principles. All AI-assisted changes were verified locally with Visual Studio C++ (cl.exe /std:c++17 /W4), run through the Git Bash test suite, and committed to GitHub under student authorship (dianaRiyahi) with co-authorship disclosure (Co-Authored-By: Claude Opus 5.5).

### 2. Test-Driven Execution Summary & Results

Acceptance tests (TC47–TC54) were written directly from the requirement specifications before implementing any code to capture baseline failure evidence.

| Milestone / Iteration | Acceptance Tests | Supplemental Scenarios | Execution Notes & Status |
|---|---|---|---|
| Iteration 5 (Baseline) | 46 / 54 PASS (8 FAIL) | N/A | Authored TC47–TC54. Failed as expected due to unknown command "search". |
| Iteration 6 (Feature Complete) | 54 / 54 PASS (0 FAIL) | 21 / 21 PASS | Implemented C++ search logic. All 54 acceptance cases & 21 supplemental tests passed. |

### 3. Summary of Files Changed or Added

- **C++ Code (6 modified files):**
  - include/FrontEnd.h & src/FrontEnd.cpp: Added command "search", permission checks, and prompt/output formatting in handleSearch().
  - include/TransactionProcessor.h & src/TransactionProcessor.cpp: Added SearchResults struct and case-insensitive substring search in search(), enforcing privacy rules for non-selling admins.
  - include/GameManager.h & src/GameManager.cpp: Added availableGames() and isSelling() query helpers.
- **Test Fixtures & Harness (50 files):**
  - 48 test files for TC47–TC54 (.inp.txt, .user.txt, .game.txt, .collection.txt, .expout.txt, .exptf.txt).
  - tests/terminal_assertions.json & tests/README.md: Updated assertion event checks and regex output validators.
- **Documentation & Harness Scripts (9 modified files):**
  - scripts/phase3_tests.py, scripts/write_phase3_report.py, README.md, docs/Phase3_Execution_Guide.md, docs/Phase3_Failure_Log.md, docs/Phase3_Format_Decisions.md, docs/Phase3_Change_Inventory.md, docs/Phase3_Test_Report.md, docs/Phase3_File_Manifest.txt.
- **Run Results (5 files):** Execution manifests and summary validation logs for Iterations 5 and 6.

### 4. Key Security & Functional Rules Implemented

- **Case-Insensitive Search:** Matches query substrings across available game titles and user account names.
- **Account Privacy Filter:** Non-admin users cannot view administrator accounts that are not actively selling games.
- **Session State Isolation:** Games listed or users deleted within the active session are not reflected in search results until subsequent sessions.
- **No Side Effects:** Executing a search command produces standard output tables but writes no Daily Transaction File (DTF) record.
