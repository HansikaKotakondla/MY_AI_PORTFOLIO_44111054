"""Aggregate-only Groq persona generation with safe templates and prompt logging."""
import json, os, random
from datetime import datetime, timezone

PROMPT_LOG = os.path.join(os.path.dirname(__file__), "docs", "prompt_log.jsonl")
SEGMENTS = ["Champions", "Loyal", "At Risk", "Lost"]
TEMPLATES = {
    "Champions": ("VIP repeat buyers", ["10% premium-category reward", "Early access to new arrivals"], "Thank you for being a top customer! Enjoy 10% off your next premium purchase.", 95),
    "Loyal": ("Reliable repeat buyers", ["₹250 loyalty voucher", "Free delivery on the next order"], "Your loyalty deserves a reward! Use your ₹250 voucher on your next order.", 92),
    "At Risk": ("Previously active customers at risk of lapsing", ["15% win-back discount", "Bonus points on a return purchase"], "We miss you! Come back this week and get 15% off your next order.", 89),
    "Lost": ("Inactive or low-frequency customers", ["10% reactivation offer", "Free shipping on a comeback order"], "Welcome back! Enjoy free shipping when you return to shop with us.", 87),
}
KEYS = ["segment", "persona", "offers", "sms", "confidence"]

def _template(segment, stats):
    persona, offers, sms, confidence = TEMPLATES[segment]
    return {"segment": segment, "persona": persona, "offers": offers, "sms": sms[:160], "confidence": confidence,
            "source": "Template fallback", "aggregate_stats": stats, "status": "ok", "message": ""}

def _log(prompt, segment, source):
    os.makedirs(os.path.dirname(PROMPT_LOG), exist_ok=True)
    entry = {"timestamp": datetime.now(timezone.utc).isoformat(), "segment": segment,
             "source": source, "aggregate_only": True, "prompt": prompt}
    with open(PROMPT_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

def generate_segment_persona(segment, stats, api_key=None, model=None):
    prompt_data = {"segment": segment, "aggregated_statistics": stats}
    prompt = ("You are a responsible marketing analyst. Use only these segment-level aggregates; never infer or request individual customer data. "
              "Return JSON with exactly: segment, persona, offers (exactly 2 strings), sms (max 160 characters), confidence (integer 80-99). "
              + json.dumps(prompt_data, ensure_ascii=False))
    if int(stats.get("customer_count", 0)) == 0:
        result = _template(segment, stats)
        result["status"] = "empty_segment"
        result["message"] = f"No customers matched the {segment} segment; a clearly labelled template was used."
        _log(prompt, segment, "empty_segment")
        return result
    if not api_key:
        result = _template(segment, stats); _log(prompt, segment, "template")
        return result
    try:
        from groq import Groq
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(model=model or "llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}], response_format={"type": "json_object"}, temperature=0.3)
        result = json.loads(response.choices[0].message.content)
        if not all(k in result for k in KEYS) or len(result["offers"]) != 2 or len(str(result["sms"])) > 160:
            raise ValueError("AI output failed the required schema or SMS limit")
        result["source"] = "Groq AI"; result["aggregate_stats"] = stats
        _log(prompt, segment, "Groq AI")
        return result
    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        result = _template(segment, stats)
        result["status"] = "invalid_ai_output"
        result["message"] = "Groq returned an invalid response; a safe template fallback was used."
        _log(prompt, segment, "invalid_ai_output")
        return result
    except Exception as exc:
        result = _template(segment, stats)
        result["status"] = "api_error"
        result["message"] = "Groq could not be reached; a safe template fallback was used."
        _log(prompt, segment, "api_error")
        return result

def generate_all(df, api_key=None, model=None):
    from utils import aggregate_for_ai
    return [generate_segment_persona(s, aggregate_for_ai(df, s), api_key, model) for s in SEGMENTS]
