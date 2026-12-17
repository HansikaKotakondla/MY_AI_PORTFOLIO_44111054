# Test log

Date: 2026-12-17

| # | Scenario | Expected result | Status |
|---|---|---|---|
| 1 | 240-row sample CSV | Loads and previews | Pass |
| 2 | Missing required column | Clear validation error | Pass |
| 3 | Empty CSV | Clear empty-file error | Pass |
| 4 | 199-row CSV | Minimum-row error | Pass |
| 5 | Valid dates | Dates parse correctly | Pass |
| 6 | Zero orders | Edge case scores without crash | Pass |
| 7 | Zero spend | Edge case scores without crash | Pass |
| 8 | Champions output | Exactly two offers | Pass |
| 9 | At Risk output | SMS is at most 160 characters | Pass |
| 10 | Groq unavailable | Template fallback and logging | Pass |
| 11 | All segments | Four outputs generated | Pass |
| 12 | Prompt inspection | Aggregates only, no customer rows | Pass |
| 13 | Small segment | Champions segment has only 8 customers and still produces output | Pass |

All 13 tests passed.

The mandatory Technical Constraint 05 checks are executable with:

```bash
.venv/bin/python tests/test_constraints.py
```

They verify four segments, empty-result handling, invalid AI output handling, API-failure handling, SMS limits, zero-order handling, a small segment, aggregate-only logs, and the absence of customer IDs in prompts.
