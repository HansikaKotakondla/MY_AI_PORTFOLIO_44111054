"""Customer Segment Persona Builder - AI-58 compliant Streamlit app."""
import os
import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv
from utils import COLS, SEGMENTS, SEG_COLORS, add_rfm, aggregate_for_ai, inr, load_default, prepare, segment_summary, to_excel, to_pdf
from personas import generate_all

load_dotenv()
st.set_page_config(page_title="Customer Segment Persona Builder", page_icon="📊", layout="wide")
st.markdown("""<style>.stApp{background:#071225}.card{padding:18px;border:1px solid #29446f;border-radius:16px;background:#101f3d;margin-bottom:14px}.sms{border-left:4px solid #38bdf8;padding:10px;background:#0b1730}</style>""", unsafe_allow_html=True)
ss = st.session_state
def configured_api_key():
    try:
        secret_key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        secret_key = ""
    return secret_key or os.getenv("GROQ_API_KEY", "")

ss.setdefault("df", load_default()); ss.setdefault("personas", None); ss.setdefault("api_key", configured_api_key())

def render_persona(p):
    offers = "".join(f"<li>{x}</li>" for x in p["offers"])
    st.markdown(f"""<div class='card'><h3>{p['segment']}</h3><p><b>Persona:</b> {p['persona']}</p>
    <p><b>AI confidence:</b> {p['confidence']}% · <b>Source:</b> {p['source']}</p>
    <b>Campaign offers</b><ul>{offers}</ul><div class='sms'><b>Promotional SMS ({len(p['sms'])}/160)</b><br>{p['sms']}</div></div>""", unsafe_allow_html=True)

st.sidebar.title("✦ PersonaIQ")
page = st.sidebar.radio("Navigation", ["Dashboard", "Upload Dataset", "RFM Analysis", "Personas & Campaigns", "Reports", "Settings"])
st.sidebar.caption(f"Dataset: {len(ss.df):,} transaction summaries")
st.title("Customer Segment Persona Builder")
st.caption("RFM segmentation and responsible, aggregate-only marketing personas")

if page == "Upload Dataset":
    st.info("Required columns: " + ", ".join(COLS) + " | Minimum 200 rows")
    upload = st.file_uploader("Upload customer_purchases.csv", type=["csv"])
    if upload:
        try:
            candidate = prepare(pd.read_csv(upload)); st.success(f"Valid file: {len(candidate):,} rows")
            st.dataframe(candidate.head(10), use_container_width=True, hide_index=True)
            if st.button("Use this dataset", type="primary"):
                ss.df, ss.personas = candidate, None; st.rerun()
        except Exception as exc:
            st.error(str(exc))
elif page == "RFM Analysis":
    rfm = add_rfm(ss.df); summary = segment_summary(ss.df)
    st.subheader("RFM scores and fixed pandas segments")
    st.dataframe(rfm[["customer_id", "recency", "frequency", "monetary", "R_score", "F_score", "M_score", "segment"]].head(100), use_container_width=True, hide_index=True)
    st.dataframe(summary, use_container_width=True, hide_index=True)
elif page == "Personas & Campaigns":
    st.subheader("One persona, two offers and one SMS per segment")
    if st.button("Generate all segment outputs", type="primary") or ss.personas:
        if ss.personas is None: ss.personas = generate_all(ss.df, ss.api_key)
        for p in ss.personas:
            if p.get("status") == "api_error":
                st.warning(f"{p['segment']}: {p['message']}")
            elif p.get("status") == "invalid_ai_output":
                st.warning(f"{p['segment']}: {p['message']}")
            elif p.get("status") == "empty_segment":
                st.info(f"{p['segment']}: {p['message']}")
            render_persona(p)
elif page == "Reports":
    st.subheader("Downloads")
    st.download_button("Download scored RFM Excel", to_excel(ss.df), "rfm_customer_report.xlsx")
    st.download_button("Download RFM PDF", to_pdf(ss.df), "rfm_customer_report.pdf")
    st.download_button("Download scored CSV", add_rfm(ss.df).to_csv(index=False), "rfm_customers.csv", "text/csv")
else:
    rfm = add_rfm(ss.df); summary = segment_summary(ss.df)
    if page == "Dashboard":
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Customers", len(rfm)); k2.metric("Total spend", inr(rfm.spend_12m.sum())); k3.metric("Avg orders", f"{rfm.orders_12m.mean():.1f}"); k4.metric("Segments", rfm.segment.nunique())
        a, b = st.columns(2)
        with a: st.plotly_chart(px.bar(summary, x="segment", y="customers", color="segment", color_discrete_map=SEG_COLORS, title="Segment size"), use_container_width=True)
        with b: st.plotly_chart(px.bar(summary, x="segment", y="total_spend_inr", color="segment", color_discrete_map=SEG_COLORS, title="Segment value (INR)"), use_container_width=True)
        st.dataframe(summary, use_container_width=True, hide_index=True)
    elif page == "Settings":
        st.subheader("AI settings")
        key = st.text_input("Groq API key", value=ss.api_key, type="password")
        if st.button("Save settings"): ss.api_key = key.strip(); st.success("Settings saved for this session.")

st.caption("Privacy rule: only segment-level aggregates are sent to the AI. Individual customer rows never leave the app.")
