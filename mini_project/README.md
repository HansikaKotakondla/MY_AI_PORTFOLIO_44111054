# Customer Segment Persona Builder

An AI-assisted Streamlit application that converts synthetic transaction summaries into RFM segments, marketing personas, campaign offers, and responsible SMS copy.

## Problem and solution

Marketers need a fast way to understand customer value and engagement. The app validates transaction data, calculates Recency, Frequency, and Monetary scores with pandas, assigns four fixed segments, and generates one persona, two offers, and one SMS per segment.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Set `GROQ_API_KEY` in `.env` or enter it in Settings. Without a key, the app uses safe template fallbacks so the demo remains functional.

## Technical controls

- The interface is built in Streamlit in `app.py`.
- The only LLM client is Groq; the key is loaded from `st.secrets` or `.env` and is never stored in source code.
- The Groq model used is `llama-3.3-70b-versatile`.
- Pandas computes all counts, totals, averages, RFM scores, segments, and dataset validation.
- Prompts receive only the aggregate fields required for the selected segment, never the full CSV or individual rows.
- Upload errors use clear UI messages. Groq connection failures, invalid AI output, and empty segments are shown as clear warnings or information messages with safe fallbacks.

## Project structure

```text
app.py                         Streamlit interface
utils.py                       Validation, RFM scoring, summaries, exports
personas.py                    Groq integration, validation, fallback, logging
data/customer_purchases.csv   Synthetic 240-row sample dataset
prompts/persona_prompt.txt    Aggregate-only AI prompt
tests/test-log.md             Test cases and results
docs/                          Improvement, safety, and prompt-log evidence
portfolio/                     Student portfolio evidence
```

## Privacy and responsible AI

Only segment-level aggregates are sent to Groq. Individual customer rows and IDs never leave the app. AI responses are schema-validated, malformed responses use a template fallback, and SMS copy is limited to 160 characters without false urgency. The sample dataset is synthetic.

## Evaluation note

The project is designed for the three evaluation priorities:

- **Correct RFM segmentation:** Recency, Frequency, and Monetary scores plus the four fixed segments are calculated with pandas in `utils.py`; the executable tests verify the expected segment count and edge cases.
- **Aggregate-only prompts:** `aggregate_for_ai()` sends only segment-level counts, averages, totals, category mode, and city-tier mix. Prompt logs are stored in `docs/prompt_log.jsonl` and are checked for the absence of customer IDs and rows.
- **Useful personas:** Each segment receives a behavior-based persona, exactly two campaign offers, and one responsible SMS of at most 160 characters. Groq output is schema-validated, with a safe template fallback when the API is unavailable or output is invalid.

See [`docs/evaluation-note.md`](docs/evaluation-note.md) for the evaluator-facing evidence map.

## Evidence

- [`tests/test-log.md`](tests/test-log.md)
- [`tests/test_constraints.py`](tests/test_constraints.py)
- [`docs/improvement.md`](docs/improvement.md)
- [`docs/responsible-ai.md`](docs/responsible-ai.md)
- [`docs/prompt_log.jsonl`](docs/prompt_log.jsonl)
- [`portfolio/`](portfolio/)

## Live app

https://myaiportfolio44111054-vx24bmhndpsqdzqrvjhkvc.streamlit.app/
