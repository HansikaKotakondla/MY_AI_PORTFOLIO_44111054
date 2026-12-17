"""Transaction data, RFM scoring, charts and exports for the project."""
import io
import os
import pandas as pd
import numpy as np

COLS = ["customer_id", "city_tier", "last_purchase_date", "orders_12m", "spend_12m", "top_category"]
SEGMENTS = ["Champions", "Loyal", "At Risk", "Lost"]
SEG_COLORS = {"Champions": "#22c55e", "Loyal": "#3b82f6", "At Risk": "#f59e0b", "Lost": "#ef4444"}
DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "customer_purchases.csv")

def generate_customers(n=1250, seed=42):
    rng = np.random.default_rng(seed)
    today = pd.Timestamp("2026-12-01")
    ids = [f"C{i:04d}" for i in range(1, n + 1)]
    tiers = rng.choice(["Tier 1", "Tier 2", "Tier 3"], n, p=[.45, .35, .20])
    orders = rng.integers(1, 18, n)
    spend = (orders * rng.integers(700, 6500, n)).astype(int)
    dates = today - pd.to_timedelta(rng.integers(1, 430, n), unit="D")
    cats = rng.choice(["Electronics", "Fashion", "Home", "Grocery", "Travel"], n)
    return pd.DataFrame({"customer_id": ids, "city_tier": tiers,
                         "last_purchase_date": dates.strftime("%Y-%m-%d"),
                         "orders_12m": orders, "spend_12m": spend, "top_category": cats})

def load_default():
    if not os.path.exists(DATA_PATH):
        os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)
        generate_customers().to_csv(DATA_PATH, index=False)
    return pd.read_csv(DATA_PATH)

def prepare(df):
    """Validate and normalize the required transaction-summary schema."""
    if df is None or df.empty:
        raise ValueError("The uploaded file is empty. Please upload at least 200 rows.")
    lookup = {c.lower().replace(" ", "_").strip(): c for c in COLS}
    df = df.rename(columns={c: lookup.get(str(c).lower().replace(" ", "_").strip(), c) for c in df.columns})
    missing = [c for c in COLS if c not in df.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    if len(df) < 200:
        raise ValueError(f"The file contains only {len(df)} rows. At least 200 rows are required.")
    out = df[COLS].copy()
    out["last_purchase_date"] = pd.to_datetime(out["last_purchase_date"], errors="coerce")
    out["orders_12m"] = pd.to_numeric(out["orders_12m"], errors="coerce")
    out["spend_12m"] = pd.to_numeric(out["spend_12m"], errors="coerce")
    out = out.dropna(subset=COLS).copy()
    if out.empty:
        raise ValueError("No valid rows remain after checking dates, orders and spend values.")
    if (out[["orders_12m", "spend_12m"]] < 0).any().any():
        raise ValueError("Orders and spend cannot be negative.")
    return out.reset_index(drop=True)

def score_quartile(s, ascending=True):
    ranked = s.rank(method="first", ascending=ascending)
    return pd.qcut(ranked, 4, labels=[1, 2, 3, 4]).astype(int)

def add_rfm(df):
    out = prepare(df) if "segment" not in df.columns else df.copy()
    if "segment" not in out.columns:
        as_of = out["last_purchase_date"].max() + pd.Timedelta(days=1)
        out["recency"] = (as_of - out["last_purchase_date"]).dt.days
        out["frequency"] = out["orders_12m"].astype(int)
        out["monetary"] = out["spend_12m"].astype(float)
        out["R_score"] = score_quartile(out["recency"], ascending=False)
        out["F_score"] = score_quartile(out["frequency"], ascending=True)
        out["M_score"] = score_quartile(out["monetary"], ascending=True)
        out["segment"] = np.select([
            (out.R_score >= 4) & (out.F_score >= 4) & (out.M_score >= 4),
            (out.R_score >= 3) & (out.F_score >= 3),
            (out.R_score <= 2) & (out.F_score >= 3),
        ], ["Champions", "Loyal", "At Risk"], default="Lost")
    return out

def segment_summary(df):
    r = add_rfm(df)
    summary = r.groupby("segment", as_index=False).agg(
        customers=("customer_id", "count"), avg_recency_days=("recency", "mean"),
        avg_orders_12m=("orders_12m", "mean"), total_spend_inr=("spend_12m", "sum"),
        avg_spend_inr=("spend_12m", "mean"), top_category=("top_category", lambda x: x.mode().iat[0]))
    summary["segment"] = pd.Categorical(summary["segment"], SEGMENTS, ordered=True)
    return summary.sort_values("segment").reset_index(drop=True)

def aggregate_for_ai(df, segment):
    r = add_rfm(df); s = r[r["segment"] == segment]
    if s.empty:
        return {"segment": segment, "customer_count": 0}
    return {"segment": segment, "customer_count": int(len(s)),
            "avg_recency_days": round(float(s.recency.mean()), 1),
            "avg_orders_12m": round(float(s.orders_12m.mean()), 1),
            "total_spend_inr": int(s.spend_12m.sum()), "avg_spend_inr": int(s.spend_12m.mean()),
            "top_category": str(s.top_category.mode().iat[0]),
            "city_tier_mix": s.city_tier.value_counts(normalize=True).round(2).to_dict()}

def inr(n):
    return "₹" + f"{int(round(n)):,}"

def to_excel(df):
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        add_rfm(df).to_excel(w, index=False, sheet_name="RFM Customers")
        segment_summary(df).to_excel(w, index=False, sheet_name="Segment Summary")
    return buf.getvalue()

def to_pdf(df):
    from fpdf import FPDF
    pdf = FPDF(); pdf.add_page(); pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 12, "Customer Segment Persona Builder - RFM Report", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)
    for _, row in segment_summary(df).iterrows():
        pdf.cell(0, 7, f"{row.segment}: {int(row.customers)} customers | Total spend Rs. {int(row.total_spend_inr):,}", new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
