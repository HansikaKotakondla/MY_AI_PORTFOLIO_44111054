# Evaluation Note

Evaluation focuses on correct RFM segmentation, aggregate-only prompts, and useful personas.

## Evidence map

| Evaluation focus | Implementation evidence | Verification |
|---|---|---|
| Correct RFM segmentation | `utils.py` computes Recency, Frequency, Monetary values, quartile scores, and the fixed `Champions`, `Loyal`, `At Risk`, and `Lost` rules with pandas. | `tests/test_constraints.py` verifies four segments, zero-order handling, and a small segment. |
| Aggregate-only prompts | `aggregate_for_ai()` creates a segment-level payload containing counts, averages, totals, category mode, and city-tier mix. Individual rows and customer IDs are not passed to Groq. | `docs/prompt_log.jsonl` records prompts with `aggregate_only: true`; tests check that customer IDs are absent. |
| Useful personas | Every segment output contains a behavior-based persona, exactly two offers, and one SMS capped at 160 characters. | Tests verify offer count and SMS length; the UI displays persona cards and clear fallback warnings. |

The sample data is synthetic and masked. Personas use purchase behavior only and do not infer sensitive characteristics. The prompt and output safeguards are documented in `README.md` and `docs/responsible-ai.md`.
