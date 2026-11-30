# Phase 5 Failure Log

CSCI 3060U - Qudsia Fawad, Diana Riyahi, Dhruv Thakar

White box unit tests for the Python Back End are in `backend_tests/` (run with pytest, also
from PyCharm). This log lists every test that failed on the Phase 4 Back End, the code that
caused it, and how it was fixed. The full per-test results are in
`docs/phase5/Phase5_Test_Report.pdf`.

## Test runs

| Run | Back End under test | Passed | Failed |
|---|---|---|---|
| Baseline | Phase 4 Back End (commit 4ae47d3) | 63 | 6 |
| Regression | Phase 5 fixes in `field_format.py` and `error_log.py` | 69 | 0 |

## Failures

| Test | What it was testing | What was wrong with the output | Error in the code | What we changed | Result after fix |
|---|---|---|---|---|---|
| `test_read_money_rejects_invalid_fields[superscript-digit]` | A money field with a superscript digit (`01².08`) is rejected | A `ValueError` escaped instead of a `FieldFormatError`, so the Back End crashed before it could print its fatal error | `FieldFormat.read_money` used `str.isdigit()`, which accepts Unicode digits such as `²`, and `int()` then failed | Require the field to be ASCII before converting it (`field.isascii()`), so bad fields raise `FieldFormatError` and the reader names the file | Pass |
| `test_read_money_rejects_invalid_fields[non-ascii-decimal]` | A money field of Arabic-Indic digits (`٠١٥.٠٨`) is rejected | The field was accepted as the valid amount 15.08 | Same: `isdigit()` accepts non-ASCII decimal digits | Same ASCII check in `read_money` | Pass |
| `test_main_returns_1_and_logs_fatal_input[fatal-unicode-money]` | A superscript digit in an input file gives a fatal error on the terminal and writes no output files | Uncaught `ValueError`; no fatal line was printed | Same `read_money` problem, seen through `main` | Same ASCII check in `read_money` | Pass |
| `test_default_stream_follows_runtime_stdout` | An `ErrorLog()` with no stream writes to the current (possibly redirected) stdout | Nothing reached the redirected stream | `ErrorLog.__init__` had `output=sys.stdout` as a default argument, which is fixed once at import time | Default is now `None`, and `sys.stdout` is looked up when the logger is created; an explicit stream is still used as given | Pass |
| `test_main_returns_1_and_logs_fatal_input[fatal-format]` | A wrong-width input line gives a fatal error line on the terminal | The fatal line was missing from the redirected stdout | Same stale `sys.stdout` in `ErrorLog` | Same `ErrorLog.__init__` change | Pass |
| `test_main_returns_1_and_logs_fatal_input[fatal-os-error]` | A missing input file gives a fatal error line on the terminal | The fatal line was missing from the redirected stdout | Same stale `sys.stdout` in `ErrorLog` | Same `ErrorLog.__init__` change | Pass |

## Path coverage

`TransactionProcessor._buy_game` was chosen for path coverage because it has a short-circuit
condition (buyer exists, then seller exists) followed by a failed-transfer exit. The four
paths are tested by `TestBuyGamePaths::test_buy_game_path[P1..P4]`. All passed in both runs.
