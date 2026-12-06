# CSCI 3060U – Generative AI Use Disclosure (Phase 4)

**Student Name:** Qudsia Fawad

**AI Tool:** Claude (Anthropic), Model: Claude Opus 5.5 (claude.ai)

**Period Covered:** November 19, 2026 – November 20, 2026

### 1. Overview of Phase 4 AI Assistance

Claude was used as a review and development assistant for the Phase 4 Back End rapid prototype. It was used to:

- compare the two replacement Front Ends we were offered (A and C);
- implement the client’s **Account Manager (AM)** requirement update in Front End A and the Back End.

All AI-assisted changes were reviewed by the student. They were built and run locally in Ubuntu (WSL) with g++ (C++17) and Python 3, and committed to GitHub under student authorship.

### 2. Tasks Completed with AI Assistance

| Task | What the AI did | Student review / decision |
|---|---|---|
| Front End choice | Built Front Ends A and C, ran the same session through both, and compared their daily transaction files and code. | Confirmed Front End A, which the repository already used. |
| Back End fit check | Ran Front End A’s output through the Back End and fed the new files back into Front End A to confirm the formats match. No Back End logic changes were needed; comments were added. | Reviewed the results. |
| AM requirement update | Implemented the AM user type in Front End A and the Back End (see Sections 3 and 4). | Reviewed the code, built it and ran the demo locally. |

### 3. Verification & Results

| Check | Result | Notes |
|---|---|---|
| Front End A regression suite (frontend_a/phase3/run_tests.sh) | 147 / 147 PASS | Run after the AM change to confirm no existing behaviour changed. |
| AM manual session | All rules behaved as required | buy and sell denied; creating or deleting an admin rejected; create, delete, refund, addcredit for another user, and listaccounts allowed. |
| Back End on sample inputs (backend/sample/) | Runs, exit status 0 | Prints the two expected failed-constraint errors (duplicate username, negative balance). |
| Front End A → Back End → Front End A round trip | New files read correctly | AM accounts created on day 1 could log in on day 2. |

As the Phase 4 handout requires, the Back End was **not** fully tested; unit testing is left for Phase 5.

### 4. Summary of Files Changed or Added

- **Front End A, C++ (14 modified files in** **frontend_a/phase2/src/):**
  - Constants.h: added the AM user type code.
  - User.h and User.cpp: added isAccountManager() and hasAdminPrivileges(). Updated canBuy(), canSell() and isValidType() for AM.
  - PrivilegedTransaction.h and .cpp: privileged commands now allow AA and AM.
  - AddCreditTransaction.cpp and SearchTransaction.cpp: the admin behaviour now also applies to AM.
  - CreateTransaction.cpp and .h, and DeleteTransaction.cpp and .h: an account manager cannot create or delete an admin.
  - BuyTransaction.h, SellTransaction.h and RefundTransaction.h: header comments updated for the new rules.
- **Back End, Python (2 modified files):**
  - backend/constants.py: added AM to the valid user types.
  - backend/transaction_processor.py: comments describing how Front End A’s 00 and 06 lines are read.
- **Documentation:**
  - README.md: modified.

### 5. Account Manager Rules Implemented

- **Admin privileges:** An AM user can run every privileged transaction (create, delete, refund, listaccounts, and addcredit for another user), and searches as an admin does.
- **No buying or selling:** buy and sell are denied for AM users.
- **No admin management:** An account manager cannot create a user of type AA or delete an existing admin.
- **Back End support:** AM accounts are read, created and written like any other account type. The AM limits are enforced in the Front End, because a daily transaction line does not record which user performed it.
