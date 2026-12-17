"""Executable checks for the mandatory AI-58 technical constraints."""
import json
import sys
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from personas import generate_all, generate_segment_persona
from utils import add_rfm, load_default, segment_summary


def main():
    df = load_default()
    rfm = add_rfm(df)
    people = generate_all(df)

    assert len(df) >= 200, "Dataset must contain at least 200 rows"
    assert set(rfm["segment"]) == {"Champions", "Loyal", "At Risk", "Lost"}
    assert len(people) == 4
    assert all(len(p["offers"]) == 2 and len(p["sms"]) <= 160 for p in people)

    zero_orders = df.copy()
    zero_orders.loc[0, "orders_12m"] = 0
    assert len(add_rfm(zero_orders)) == len(df)
    assert int(segment_summary(df)["customers"].min()) <= 10, "Dataset must include a small segment"

    empty = generate_segment_persona("Lost", {"segment": "Lost", "customer_count": 0})
    assert empty["status"] == "empty_segment"

    class InvalidCompletions:
        def create(self, **kwargs):
            return types.SimpleNamespace(choices=[types.SimpleNamespace(message=types.SimpleNamespace(content="not-json"))])

    class InvalidClient:
        def __init__(self, api_key):
            self.chat = types.SimpleNamespace(completions=InvalidCompletions())

    sys.modules["groq"] = types.SimpleNamespace(Groq=InvalidClient)
    invalid = generate_segment_persona("Loyal", {"segment": "Loyal", "customer_count": 2}, api_key="test")
    assert invalid["status"] == "invalid_ai_output"

    class FailingClient:
        def __init__(self, api_key):
            raise RuntimeError("network unavailable")

    sys.modules["groq"] = types.SimpleNamespace(Groq=FailingClient)
    failed = generate_segment_persona("At Risk", {"segment": "At Risk", "customer_count": 2}, api_key="test")
    assert failed["status"] == "api_error"

    log_entries = [json.loads(line) for line in Path("docs/prompt_log.jsonl").read_text().splitlines() if line.strip()]
    assert all(entry.get("aggregate_only") is True for entry in log_entries)
    log_text = Path("docs/prompt_log.jsonl").read_text()
    assert "customer_id" not in log_text and "C0001" not in log_text

    print("TECHNICAL_CONSTRAINTS_05_CHECK_PASSED")
    print("normal_segments = 4")
    print("empty_status =", empty["status"])
    print("invalid_status =", invalid["status"])
    print("api_status =", failed["status"])
    print("SMS limits passed")


if __name__ == "__main__":
    main()
