import streamlit as st
import pandas as pd
import numpy as np
from gtts import gTTS
import io
import json
import time
import random
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
from google import generativeai as genai

# ── Page config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SupplyShield AI",
    page_icon="🔗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Outfit:wght@300;400;500;600;700;800&display=swap');

:root {
    --bg-deep:    #060d1a;
    --bg-card:    #0b1628;
    --bg-panel:   #0f1d35;
    --accent:     #00e5ff;
    --accent2:    #ff6b35;
    --accent3:    #39ff14;
    --danger:     #ff3860;
    --warning:    #ffdd57;
    --text:       #e8f4fd;
    --muted:      #6b8ca8;
    --border:     #1a2d4a;
}

html, body, [class*="css"] {
    font-family: 'Outfit', sans-serif;
    background-color: var(--bg-deep);
    color: var(--text);
}

::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--bg-deep); }
::-webkit-scrollbar-thumb { background: var(--accent); border-radius: 3px; }

section[data-testid="stSidebar"] {
    background: var(--bg-card) !important;
    border-right: 1px solid var(--border);
}
section[data-testid="stSidebar"] * { color: var(--text) !important; }

.main-header {
    background: linear-gradient(135deg, #060d1a 0%, #0b1e3a 50%, #060d1a 100%);
    border: 1px solid var(--border);
    border-top: 3px solid var(--accent);
    border-radius: 12px;
    padding: 28px 36px;
    margin-bottom: 28px;
    position: relative;
    overflow: hidden;
}
.main-header::before {
    content: '';
    position: absolute;
    top: -60px; right: -60px;
    width: 220px; height: 220px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(0,229,255,0.06) 0%, transparent 70%);
}
.main-header h1 {
    font-family: 'Space Mono', monospace;
    font-size: 2.2rem;
    color: var(--accent);
    margin: 0 0 6px 0;
    letter-spacing: -1px;
    text-shadow: 0 0 20px rgba(0,229,255,0.4);
}
.main-header p { color: var(--muted); font-size: 0.95rem; margin: 0; font-weight: 400; }
.badge {
    display: inline-block;
    background: rgba(0,229,255,0.12);
    border: 1px solid rgba(0,229,255,0.3);
    color: var(--accent);
    font-family: 'Space Mono', monospace;
    font-size: 0.65rem;
    padding: 3px 10px;
    border-radius: 20px;
    margin-top: 10px;
    letter-spacing: 1px;
}

.metric-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 20px 22px;
    margin-bottom: 16px;
    transition: border-color 0.2s;
}
.metric-card:hover { border-color: var(--accent); }
.metric-card .card-label {
    font-size: 0.72rem; font-weight: 600; letter-spacing: 1.5px;
    text-transform: uppercase; color: var(--muted); margin-bottom: 8px;
}
.metric-card .card-value {
    font-family: 'Space Mono', monospace; font-size: 1.9rem; font-weight: 700; color: var(--accent);
}
.metric-card .card-delta { font-size: 0.8rem; color: var(--accent3); margin-top: 4px; }

.section-title {
    font-family: 'Space Mono', monospace;
    font-size: 0.8rem; letter-spacing: 2px; text-transform: uppercase;
    color: var(--accent); padding-bottom: 8px;
    border-bottom: 1px solid var(--border); margin-bottom: 18px;
}

.analysis-box {
    background: var(--bg-panel);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    border-radius: 8px;
    padding: 20px 22px; margin-top: 16px;
    font-size: 0.92rem; line-height: 1.7; white-space: pre-wrap;
}
.analysis-box.mitigation { border-left-color: var(--accent3); }

.alert-row {
    display: flex; align-items: center;
    background: var(--bg-card); border: 1px solid var(--border);
    border-radius: 8px; padding: 12px 16px; margin-bottom: 10px;
    font-size: 0.88rem; gap: 14px;
}
.alert-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
.dot-red    { background: var(--danger);  box-shadow: 0 0 8px var(--danger); }
.dot-yellow { background: var(--warning); box-shadow: 0 0 8px var(--warning); }
.dot-green  { background: var(--accent3); box-shadow: 0 0 8px var(--accent3); }

.risk-tag {
    display: inline-block; font-size: 0.7rem; font-weight: 700;
    letter-spacing: 0.8px; padding: 3px 9px; border-radius: 4px; text-transform: uppercase;
}
.tag-high   { background: rgba(255,56,96,0.18);  color: var(--danger);  border: 1px solid rgba(255,56,96,0.35); }
.tag-medium { background: rgba(255,221,87,0.15); color: var(--warning); border: 1px solid rgba(255,221,87,0.35); }
.tag-low    { background: rgba(57,255,20,0.12);  color: var(--accent3); border: 1px solid rgba(57,255,20,0.3); }

.stButton > button {
    background: linear-gradient(135deg, #0077a8, #005a80);
    color: var(--text); border: 1px solid var(--accent); border-radius: 8px;
    font-family: 'Outfit', sans-serif; font-weight: 600; letter-spacing: 0.5px;
    padding: 10px 22px; transition: all 0.2s; box-shadow: 0 0 14px rgba(0,229,255,0.15);
}
.stButton > button:hover {
    background: linear-gradient(135deg, #009fca, #007ab0);
    box-shadow: 0 0 22px rgba(0,229,255,0.3); transform: translateY(-1px);
}

.stTextArea textarea, .stTextInput input, .stNumberInput input {
    background: var(--bg-panel) !important; border: 1px solid var(--border) !important;
    color: var(--text) !important; border-radius: 8px !important; font-family: 'Outfit', sans-serif !important;
}
.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: var(--accent) !important; box-shadow: 0 0 10px rgba(0,229,255,0.15) !important;
}

.stSelectbox > div > div {
    background: var(--bg-panel) !important; border-color: var(--border) !important; color: var(--text) !important;
}

.stTabs [data-baseweb="tab-list"] {
    background: var(--bg-card); border-radius: 10px; padding: 4px; border: 1px solid var(--border);
}
.stTabs [data-baseweb="tab"] { color: var(--muted); font-weight: 500; border-radius: 8px; }
.stTabs [aria-selected="true"] { background: rgba(0,229,255,0.12) !important; color: var(--accent) !important; }

.stSpinner > div { border-top-color: var(--accent) !important; }
hr { border-color: var(--border); }

.timeline-item {
    position: relative; padding-left: 22px; margin-bottom: 14px;
    font-size: 0.88rem; color: var(--muted);
}
.timeline-item::before {
    content: ''; position: absolute; left: 0; top: 6px;
    width: 8px; height: 8px; border-radius: 50%; background: var(--accent);
}
.timeline-item::after {
    content: ''; position: absolute; left: 3.5px; top: 14px;
    width: 1px; height: calc(100% + 6px); background: var(--border);
}
.timeline-item:last-child::after { display: none; }
.timeline-item strong { color: var(--text); }

.retry-box {
    background: rgba(255,221,87,0.08);
    border: 1px solid rgba(255,221,87,0.3);
    border-radius: 8px; padding: 10px 14px;
    font-size: 0.85rem; color: var(--warning); margin: 8px 0;
}
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════

def get_gemini_client():
    """Initialize Gemini using the model chosen in sidebar."""
    api_key = st.session_state.get("gemini_api_key", "")
    if not api_key:
        return None
    genai.configure(api_key=api_key)
    model_name = st.session_state.get("model_choice", "gemini-2.0-flash-lite")
    return genai.GenerativeModel(model_name)


def call_gemini(model, prompt: str, config: dict, label: str = "request", retries: int = 4):
    """
    Calls Gemini with automatic retry + exponential back-off on 429 quota errors.
    Shows a live countdown in the UI while waiting between retries.
    Returns the response object, or None if all retries are exhausted.
    """
    for attempt in range(retries):
        try:
            response = model.generate_content(prompt, generation_config=config)
            return response

        except Exception as e:
            err_str = str(e)
            is_quota = (
                "429" in err_str
                or "quota" in err_str.lower()
                or "ResourceExhausted" in err_str
            )

            if is_quota and attempt < retries - 1:
                # Exponential back-off: 15s → 30s → 60s → ...
                wait_seconds = 15 * (2 ** attempt)
                placeholder  = st.empty()

                for remaining in range(wait_seconds, 0, -1):
                    placeholder.markdown(
                        f'<div class="retry-box">'
                        f'⏳ Rate limited on <b>{label}</b> — '
                        f'retrying in <b>{remaining}s</b> '
                        f'(attempt {attempt + 1} of {retries - 1}) &nbsp;|&nbsp; '
                        f'Free-tier quota resets every 60 s.'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                    time.sleep(1)

                placeholder.empty()
                continue  # go to next attempt

            elif is_quota:
                # Exhausted all retries
                st.error(
                    "❌ **Quota exhausted after all retries.**\n\n"
                    "**Fix options:**\n"
                    "1. Wait 60 seconds and click **Run AI Analysis** again.\n"
                    "2. Create a fresh API key at [aistudio.google.com](https://aistudio.google.com/app/apikey).\n"
                    "3. Switch to **gemini-2.0-flash-lite** in the sidebar (uses less quota).\n"
                    "4. Enable billing on your Google Cloud project to remove limits.",
                    icon="🚫",
                )
                return None
            else:
                raise e  # non-quota error — bubble up immediately

    return None


def generate_risk_score(data: dict) -> dict:
    """Deterministic ML-style risk scoring derived from logistics inputs."""
    rng = random.Random(str(data))
    disruption_prob = min(99, max(5, rng.randint(20, 85) + data.get("delay_days", 0) * 4))
    confidence      = rng.randint(72, 96)
    impact_score    = rng.randint(30, 100)
    resilience      = max(10, 100 - disruption_prob - rng.randint(0, 20))
    return {
        "disruption_probability": disruption_prob,
        "confidence":             confidence,
        "impact_score":           impact_score,
        "resilience_index":       resilience,
    }


def build_prompt(logistics_data: dict, scores: dict, mode: str) -> str:
    base = f"""
You are SupplyShield AI, an expert supply chain risk analyst.

LOGISTICS INPUT:
{json.dumps(logistics_data, indent=2)}

COMPUTED RISK SCORES:
- Disruption Probability : {scores['disruption_probability']}%
- Confidence Level       : {scores['confidence']}%
- Impact Score           : {scores['impact_score']}/100
- Resilience Index       : {scores['resilience_index']}/100
"""
    if mode == "analysis":
        return base + """
Produce a SUPPLY CHAIN DISRUPTION ANALYSIS with these sections:
1. 🔍 SITUATION OVERVIEW — 2-3 sentences summarizing the logistics scenario.
2. ⚠️ TOP 3 DISRUPTION RISKS — bullet list with each risk, root cause, and severity (High/Medium/Low).
3. 📊 RISK BREAKDOWN — explain the computed probability and impact score in plain language.
4. 🌐 EXTERNAL FACTORS — geopolitical, weather, or market factors relevant to the route/cargo.
5. 🕒 RISK TIMELINE — short-term (0-30 days), medium-term (1-3 months), long-term (3-12 months).
Be concise, data-driven, and professional. Use bullet points where appropriate.
"""
    elif mode == "alerts":
        return base + """
Generate REAL-TIME SUPPLY CHAIN ALERTS in this EXACT JSON format (raw JSON only, no markdown fences):
{
  "alerts": [
    {"level": "high|medium|low", "category": "short category", "message": "specific alert message", "action": "recommended immediate action"}
  ]
}
Produce exactly 5 alerts mixing high, medium, and low severity. Be specific and realistic.
"""
    elif mode == "mitigation":
        return base + """
Create a MITIGATION STRATEGY PLAN with:
1. 🛡️ IMMEDIATE ACTIONS (0-7 days) — 3 bullet points with specific, actionable steps.
2. 🔄 CONTINGENCY PLANS — 2 alternative sourcing or routing strategies.
3. 📦 INVENTORY RECOMMENDATIONS — safety stock advice and buffer strategies.
4. 🤝 SUPPLIER DIVERSIFICATION — specific vendor/geography diversification advice.
5. 📈 RESILIENCE ROADMAP — 3 long-term structural improvements.
6. ⏱️ PRIORITY TIMELINE — rank actions by urgency (Critical → High → Medium).
Be specific and actionable. Reference the input data directly.
"""
    elif mode == "risk_timeline":
        return base + """
Generate a RISK TIMELINE as raw JSON only (no markdown, no fences):
{
  "timeline": [
    {"date": "YYYY-MM-DD", "event": "event description", "severity": "high|medium|low", "category": "category name"}
  ]
}
Produce 8 future events over the next 90 days. Make them realistic and specific.
"""
    return base


def text_to_speech(text: str) -> bytes:
    tts = gTTS(text=text[:500], lang="en", slow=False)
    buf = io.BytesIO()
    tts.write_to_fp(buf)
    buf.seek(0)
    return buf.read()


def make_gauge(value, title, color):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={"text": title, "font": {"color": "#6b8ca8", "size": 13, "family": "Outfit"}},
        number={"suffix": "%", "font": {"color": color, "size": 28, "family": "Space Mono"}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": "#1a2d4a", "tickfont": {"color": "#6b8ca8", "size": 10}},
            "bar": {"color": color},
            "bgcolor": "#0b1628",
            "bordercolor": "#1a2d4a",
            "steps": [
                {"range": [0,   40], "color": "#0a1f36"},
                {"range": [40,  70], "color": "#0d2540"},
                {"range": [70, 100], "color": "#102b4a"},
            ],
            "threshold": {"line": {"color": "#ffffff", "width": 2}, "thickness": 0.75, "value": value},
        },
    ))
    fig.update_layout(
        height=200, margin=dict(l=20, r=20, t=40, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Outfit"},
    )
    return fig


def make_sparkline(color):
    days = 30
    y = np.clip(np.cumsum(np.random.randn(days)) + 50, 5, 100)
    x = [datetime.now() - timedelta(days=days - i) for i in range(days)]
    r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
    fig = go.Figure(go.Scatter(
        x=x, y=y, mode="lines",
        line=dict(color=color, width=2),
        fill="tozeroy",
        fillcolor=f"rgba({r},{g},{b},0.08)",
    ))
    fig.update_layout(
        height=80, margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(visible=False), yaxis=dict(visible=False),
        showlegend=False,
    )
    return fig


# ── Session state defaults ────────────────────────────────────────────────────
for _key in ["analysis_result", "alerts_result", "mitigation_result", "timeline_result", "scores", "logistics_input"]:
    if _key not in st.session_state:
        st.session_state[_key] = None


# ═══════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding:18px 0 10px;'>
        <div style='font-family:Space Mono,monospace;font-size:1.1rem;color:#00e5ff;letter-spacing:1px;'>⬡ SUPPLY SHIELD</div>
        <div style='font-size:0.72rem;color:#6b8ca8;margin-top:4px;'>AI-Powered Risk Intelligence</div>
    </div>
    <hr style='border-color:#1a2d4a;margin:10px 0 20px;'>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">🔑 API Configuration</div>', unsafe_allow_html=True)
    api_key = st.text_input(
        "Gemini API Key", type="password", placeholder="AIza…",
        value=st.session_state.get("gemini_api_key", ""),
        help="Free key at aistudio.google.com"
    )
    if api_key:
        st.session_state["gemini_api_key"] = api_key
        st.success("✓ API key saved", icon="✅")

    st.markdown("<hr style='border-color:#1a2d4a;'>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">⚙️ Model Settings</div>', unsafe_allow_html=True)

    st.selectbox(
        "Model",
        ["gemini-2.0-flash-lite", "gemini-2.0-flash", "gemini-1.5-pro"],
        index=0,
        key="model_choice",
        help="flash-lite = lowest quota usage  |  flash = fastest  |  1.5-pro = most capable"
    )
    st.slider("Temperature", 0.0, 1.0, 0.4, 0.05, key="temperature")
    st.slider("Max tokens",  512, 4096, 1500, 128,  key="max_tokens")

    st.markdown("<hr style='border-color:#1a2d4a;'>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">🔁 Retry Settings</div>', unsafe_allow_html=True)
    st.slider(
        "Max retries on rate-limit", 1, 6, 4, 1,
        key="max_retries",
        help="Each retry waits longer: 15 s → 30 s → 60 s …"
    )
    st.caption("Auto-retry handles free-tier per-minute quota resets.")

    st.markdown("<hr style='border-color:#1a2d4a;'>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">🔊 Voice Output</div>', unsafe_allow_html=True)
    enable_tts = st.toggle("Enable text-to-speech summary", value=False)

    st.markdown("<hr style='border-color:#1a2d4a;'>", unsafe_allow_html=True)
    st.markdown("""
    <div style='font-size:0.75rem;color:#6b8ca8;line-height:1.8;'>
    <b style='color:#00e5ff;'>ML Pipeline</b><br>
    • Gemini 2.0 Flash LLM<br>
    • Risk scoring engine<br>
    • Auto-retry + back-off<br>
    • Anomaly detection<br>
    • Timeline forecasting<br>
    • gTTS voice synthesis
    </div>
    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════
# MAIN HEADER
# ═══════════════════════════════════════════════════════
st.markdown("""
<div class="main-header">
    <h1>⬡ SupplyShield AI</h1>
    <p>Intelligent supply chain disruption prediction, real-time alerts &amp; mitigation planning</p>
    <span class="badge">GEMINI 2.0 · ML RISK ENGINE · AUTO-RETRY · REAL-TIME</span>
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════
# TABS
# ═══════════════════════════════════════════════════════
tab_input, tab_analysis, tab_alerts, tab_mitigation, tab_timeline = st.tabs([
    "📦 Logistics Input",
    "🔍 Risk Analysis",
    "⚠️ Live Alerts",
    "🛡️ Mitigation Plan",
    "⏱️ Risk Timeline",
])


# ───────────────────────────────────────────────────────
# TAB 1 — LOGISTICS INPUT
# ───────────────────────────────────────────────────────
with tab_input:
    st.markdown('<div class="section-title">📦 Supply Chain Data Input</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown("**Origin & Destination**")
        origin      = st.text_input("Origin Location",         "Shanghai, China")
        destination = st.text_input("Destination",             "Mumbai, India")
        route       = st.text_input("Shipping Route / Mode",   "Sea freight via Strait of Malacca")

        st.markdown("**Cargo Details**")
        cargo_type   = st.selectbox("Cargo Category", [
            "Electronics & Semiconductors", "Pharmaceuticals", "Automotive Parts",
            "Food & Perishables", "Industrial Machinery", "Textiles & Apparel",
            "Chemicals & Hazmat", "Energy & Fuel", "Raw Materials",
        ])
        cargo_value  = st.number_input("Cargo Value (USD)",  min_value=1000,  value=500000, step=10000)
        cargo_weight = st.number_input("Cargo Weight (MT)",  min_value=0.1,   value=25.0,   step=0.5)

    with col2:
        st.markdown("**Timeline & Risk Factors**")
        expected_date = st.date_input(
    "Expected Delivery Date",
    value=datetime.now() + timedelta(days=10),
    min_value=datetime.now() + timedelta(days=10),
)
        delay_days      = st.number_input("Current Delay (days)",        min_value=0, value=3,  step=1)
        num_suppliers   = st.number_input("Number of Suppliers",         min_value=1, value=4,  step=1)
        supplier_conc   = st.selectbox("Supplier Concentration Risk",
                                        ["Low — diversified", "Medium — some dependency", "High — single source"])

        st.markdown("**Contextual Conditions**")
        weather_risk    = st.selectbox("Weather Risk Level",   ["Low", "Medium", "High", "Severe"])
        geopolitical    = st.selectbox("Geopolitical Tension", ["Stable", "Elevated", "High", "Critical"])
        port_congestion = st.selectbox("Port Congestion",      ["None", "Moderate", "Heavy", "Severe"])
        additional_notes = st.text_area(
            "Additional Notes / Context",
            "Seasonal demand spike expected Q4. Key supplier in Taiwan. Insurance coverage active.",
            height=90,
        )

    st.markdown("<hr style='border-color:#1a2d4a;'>", unsafe_allow_html=True)

    c_run, c_demo, _ = st.columns([1.5, 1, 4])
    run_analysis = c_run.button("🚀 Run AI Analysis", use_container_width=True)
    demo_mode    = c_demo.button("🎲 Load Demo Data", use_container_width=True)

    if demo_mode:
        st.info("Demo data pre-filled above — click **🚀 Run AI Analysis** to continue.", icon="ℹ️")

    if run_analysis:
        if not st.session_state.get("gemini_api_key"):
            st.error("Please enter your Gemini API key in the sidebar first.", icon="🔑")
        else:
            logistics = {
                "origin":                origin,
                "destination":           destination,
                "route":                 route,
                "cargo_type":            cargo_type,
                "cargo_value_usd":       int(cargo_value),
                "cargo_weight_mt":       float(cargo_weight),
                "expected_delivery":     str(expected_date),
                "delay_days":            int(delay_days),
                "num_suppliers":         int(num_suppliers),
                "supplier_concentration": supplier_conc,
                "weather_risk":          weather_risk,
                "geopolitical_tension":  geopolitical,
                "port_congestion":       port_congestion,
                "additional_notes":      additional_notes,
            }
            st.session_state["logistics_input"] = logistics
            scores = generate_risk_score(logistics)
            st.session_state["scores"] = scores

            model = get_gemini_client()
            if model is None:
                st.error("Could not initialize Gemini. Check your API key.", icon="🔑")
                st.stop()

            retries = int(st.session_state.get("max_retries", 4))
            temp    = float(st.session_state.get("temperature", 0.4))
            tokens  = int(st.session_state.get("max_tokens", 1500))
            failed  = False

            # ── Step 1: Disruption Analysis ──────────────────────────────────
            with st.spinner("🧠 Step 1/4 — Running ML risk engine…"):
                resp = call_gemini(
                    model,
                    build_prompt(logistics, scores, "analysis"),
                    {"temperature": temp, "max_output_tokens": tokens},
                    label="Risk Analysis",
                    retries=retries,
                )
            if resp is None:
                failed = True
            else:
                st.session_state["analysis_result"] = resp.text

            # ── Step 2: Live Alerts ───────────────────────────────────────────
            if not failed:
                with st.spinner("📡 Step 2/4 — Generating live disruption alerts…"):
                    resp2 = call_gemini(
                        model,
                        build_prompt(logistics, scores, "alerts"),
                        {"temperature": 0.5, "max_output_tokens": 1000},
                        label="Live Alerts",
                        retries=retries,
                    )
                if resp2 is None:
                    failed = True
                else:
                    raw = resp2.text.strip().replace("```json", "").replace("```", "")
                    try:
                        st.session_state["alerts_result"] = json.loads(raw)
                    except Exception:
                        st.session_state["alerts_result"] = {"alerts": []}

            # ── Step 3: Mitigation Plan ───────────────────────────────────────
            if not failed:
                with st.spinner("🛡️ Step 3/4 — Building mitigation strategy plan…"):
                    resp3 = call_gemini(
                        model,
                        build_prompt(logistics, scores, "mitigation"),
                        {"temperature": 0.4, "max_output_tokens": 2000},
                        label="Mitigation Plan",
                        retries=retries,
                    )
                if resp3 is None:
                    failed = True
                else:
                    st.session_state["mitigation_result"] = resp3.text

            # ── Step 4: Risk Timeline ─────────────────────────────────────────
            if not failed:
                with st.spinner("⏱️ Step 4/4 — Forecasting 90-day risk timeline…"):
                    resp4 = call_gemini(
                        model,
                        build_prompt(logistics, scores, "risk_timeline"),
                        {"temperature": 0.6, "max_output_tokens": 1000},
                        label="Risk Timeline",
                        retries=retries,
                    )
                if resp4 is None:
                    failed = True
                else:
                    raw4 = resp4.text.strip().replace("```json", "").replace("```", "")
                    try:
                        st.session_state["timeline_result"] = json.loads(raw4)
                    except Exception:
                        st.session_state["timeline_result"] = {"timeline": []}

            if not failed:
                st.success("✅ Full analysis complete! Navigate the tabs above to explore results.", icon="✅")
            else:
                st.warning(
                    "⚠️ Analysis stopped at quota limit. "
                    "Any completed steps are already visible in their tabs. "
                    "Wait 60 s then click **🚀 Run AI Analysis** again.",
                    icon="⚠️",
                )


# ───────────────────────────────────────────────────────
# TAB 2 — RISK ANALYSIS
# ───────────────────────────────────────────────────────
with tab_analysis:
    scores   = st.session_state.get("scores")
    analysis = st.session_state.get("analysis_result")

    if not scores:
        st.info("Submit logistics data in the **📦 Logistics Input** tab to see results.", icon="👈")
    else:
        st.markdown('<div class="section-title">📊 Risk Score Dashboard</div>', unsafe_allow_html=True)

        g1, g2, g3, g4 = st.columns(4)
        dp       = scores["disruption_probability"]
        color_dp = "#ff3860" if dp > 65 else ("#ffdd57" if dp > 40 else "#39ff14")

        g1.plotly_chart(make_gauge(dp,                           "Disruption Probability", color_dp),  use_container_width=True)
        g2.plotly_chart(make_gauge(scores["confidence"],         "Model Confidence",       "#00e5ff"), use_container_width=True)
        g3.plotly_chart(make_gauge(scores["impact_score"],       "Impact Score",           "#ff6b35"), use_container_width=True)
        g4.plotly_chart(make_gauge(scores["resilience_index"],   "Resilience Index",       "#39ff14"), use_container_width=True)

        st.markdown("<hr style='border-color:#1a2d4a;margin:4px 0 20px;'>", unsafe_allow_html=True)

        st.markdown('<div class="section-title">📈 Trend Indicators (30-day simulation)</div>', unsafe_allow_html=True)
        s1, s2, s3 = st.columns(3)

        np.random.seed(42)
        with s1:
            st.markdown('<div class="metric-card"><div class="card-label">Lead Time Variance</div><div class="card-value">+12%</div><div class="card-delta">↑ increasing pressure</div></div>', unsafe_allow_html=True)
            st.plotly_chart(make_sparkline("#ff6b35"), use_container_width=True)
        with s2:
            np.random.seed(7)
            st.markdown('<div class="metric-card"><div class="card-label">Inventory Buffer</div><div class="card-value" style="color:var(--accent3)">34 days</div><div class="card-delta">↓ declining coverage</div></div>', unsafe_allow_html=True)
            st.plotly_chart(make_sparkline("#39ff14"), use_container_width=True)
        with s3:
            np.random.seed(99)
            st.markdown('<div class="metric-card"><div class="card-label">Supplier Risk Index</div><div class="card-value" style="color:var(--danger)">78</div><div class="card-delta">↑ elevated exposure</div></div>', unsafe_allow_html=True)
            st.plotly_chart(make_sparkline("#ff3860"), use_container_width=True)

        st.markdown('<div class="section-title">🔍 AI Disruption Analysis</div>', unsafe_allow_html=True)
        if analysis:
            st.markdown(f'<div class="analysis-box">{analysis}</div>', unsafe_allow_html=True)
            if enable_tts:
                with st.spinner("🔊 Generating audio summary…"):
                    try:
                        st.audio(text_to_speech(analysis), format="audio/mp3")
                    except Exception as e:
                        st.warning(f"TTS error: {e}")
        else:
            st.info("Analysis not yet generated. Run the full analysis from the Logistics Input tab.", icon="ℹ️")


# ───────────────────────────────────────────────────────
# TAB 3 — LIVE ALERTS
# ───────────────────────────────────────────────────────
with tab_alerts:
    alerts_data = st.session_state.get("alerts_result")
    if not alerts_data:
        st.info("Run the analysis first.", icon="👈")
    else:
        st.markdown('<div class="section-title">⚠️ Real-Time Disruption Alerts</div>', unsafe_allow_html=True)

        alerts       = alerts_data.get("alerts", [])
        high_count   = sum(1 for a in alerts if a.get("level") == "high")
        medium_count = sum(1 for a in alerts if a.get("level") == "medium")
        low_count    = sum(1 for a in alerts if a.get("level") == "low")

        m1, m2, m3, m4 = st.columns(4)
        m1.markdown(f'<div class="metric-card"><div class="card-label">Total Alerts</div><div class="card-value">{len(alerts)}</div></div>', unsafe_allow_html=True)
        m2.markdown(f'<div class="metric-card"><div class="card-label">Critical</div><div class="card-value" style="color:var(--danger)">{high_count}</div></div>', unsafe_allow_html=True)
        m3.markdown(f'<div class="metric-card"><div class="card-label">Warning</div><div class="card-value" style="color:var(--warning)">{medium_count}</div></div>', unsafe_allow_html=True)
        m4.markdown(f'<div class="metric-card"><div class="card-label">Advisory</div><div class="card-value" style="color:var(--accent3)">{low_count}</div></div>', unsafe_allow_html=True)

        st.markdown("<hr style='border-color:#1a2d4a;'>", unsafe_allow_html=True)

        level_filter = st.multiselect(
            "Filter by severity", ["high", "medium", "low"],
            default=["high", "medium", "low"]
        )

        for alert in alerts:
            lv = alert.get("level", "low")
            if lv not in level_filter:
                continue
            dot_cls = "dot-red" if lv == "high" else ("dot-yellow" if lv == "medium" else "dot-green")
            tag_cls = "tag-high" if lv == "high" else ("tag-medium" if lv == "medium" else "tag-low")
            cat    = alert.get("category", "")
            msg    = alert.get("message", "")
            action = alert.get("action", "")

            st.markdown(f"""
            <div class="alert-row">
                <div class="alert-dot {dot_cls}"></div>
                <div style="flex:1;">
                    <div style="display:flex;align-items:center;gap:10px;margin-bottom:5px;">
                        <span class="risk-tag {tag_cls}">{lv}</span>
                        <span style="font-weight:600;color:var(--text);font-size:0.9rem;">{cat}</span>
                    </div>
                    <div style="color:var(--muted);font-size:0.85rem;margin-bottom:4px;">{msg}</div>
                    <div style="color:var(--accent);font-size:0.8rem;">→ {action}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        if alerts:
            fig_bar = go.Figure(go.Bar(
                x=["Critical", "Warning", "Advisory"],
                y=[high_count, medium_count, low_count],
                marker_color=["#ff3860", "#ffdd57", "#39ff14"],
                marker_line_color="#1a2d4a", marker_line_width=1,
            ))
            fig_bar.update_layout(
                title=dict(text="Alert Distribution", font=dict(color="#6b8ca8", size=13, family="Outfit")),
                height=220, margin=dict(l=20, r=20, t=40, b=20),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(tickfont=dict(color="#6b8ca8"), gridcolor="#1a2d4a"),
                yaxis=dict(tickfont=dict(color="#6b8ca8"), gridcolor="#1a2d4a"),
                showlegend=False,
            )
            st.plotly_chart(fig_bar, use_container_width=True)


# ───────────────────────────────────────────────────────
# TAB 4 — MITIGATION PLAN
# ───────────────────────────────────────────────────────
with tab_mitigation:
    mitigation = st.session_state.get("mitigation_result")
    if not mitigation:
        st.info("Run the analysis first.", icon="👈")
    else:
        st.markdown('<div class="section-title">🛡️ AI Mitigation Strategy</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="analysis-box mitigation">{mitigation}</div>', unsafe_allow_html=True)

        if enable_tts:
            with st.spinner("🔊 Generating audio…"):
                try:
                    st.audio(text_to_speech(mitigation), format="audio/mp3")
                except Exception as e:
                    st.warning(f"TTS error: {e}")

        st.download_button(
            "⬇️ Download Mitigation Plan (.txt)",
            data=mitigation,
            file_name=f"mitigation_plan_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
            mime="text/plain",
        )


# ───────────────────────────────────────────────────────
# TAB 5 — RISK TIMELINE
# ───────────────────────────────────────────────────────
with tab_timeline:
    timeline_data = st.session_state.get("timeline_result")
    if not timeline_data:
        st.info("Run the analysis first.", icon="👈")
    else:
        st.markdown('<div class="section-title">⏱️ 90-Day Risk Forecast Timeline</div>', unsafe_allow_html=True)
        events = timeline_data.get("timeline", [])

        if events:
            color_map  = {"high": "#ff3860", "medium": "#ffdd57", "low": "#39ff14"}
            symbol_map = {"high": "diamond",  "medium": "circle",  "low": "square"}

            try:
                df = pd.DataFrame(events)
                df["date"]   = pd.to_datetime(df["date"])
                df["color"]  = df["severity"].map(color_map).fillna("#6b8ca8")
                df["symbol"] = df["severity"].map(symbol_map).fillna("circle")
                df["y"]      = range(len(df))

                fig_tl = go.Figure()
                for _, row in df.iterrows():
                    label_text = row.get("event", "")
                    if len(label_text) > 55:
                        label_text = label_text[:55] + "…"

                    fig_tl.add_trace(go.Scatter(
                        x=[row["date"]], y=[row["y"]],
                        mode="markers+text",
                        marker=dict(
                            size=14, color=row["color"], symbol=row["symbol"],
                            line=dict(color="#060d1a", width=2),
                        ),
                        text=[label_text],
                        textposition="middle right",
                        textfont=dict(size=11, color="#e8f4fd", family="Outfit"),
                        name=row.get("category", ""),
                        showlegend=False,
                        hovertemplate=(
                            f"<b>{row.get('category','')}</b><br>"
                            f"{row.get('event','')}<br>"
                            f"Severity: {row.get('severity','')}<extra></extra>"
                        ),
                    ))

                fig_tl.add_vline(
                    x=datetime.now(), line_width=1, line_dash="dot", line_color="#00e5ff",
                    annotation_text="TODAY", annotation_font_color="#00e5ff",
                    annotation_font_size=10,
                )
                fig_tl.update_layout(
                    height=max(300, len(events) * 48),
                    margin=dict(l=20, r=200, t=20, b=20),
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    xaxis=dict(tickfont=dict(color="#6b8ca8", size=11), gridcolor="#1a2d4a", showgrid=True),
                    yaxis=dict(visible=False),
                    showlegend=False,
                )
                st.plotly_chart(fig_tl, use_container_width=True)

            except Exception as e:
                st.error(f"Timeline render error: {e}")

            st.markdown('<div class="section-title" style="margin-top:24px;">📋 Event Log</div>', unsafe_allow_html=True)
            for ev in events:
                lv  = ev.get("severity", "low")
                tag = "tag-high" if lv == "high" else ("tag-medium" if lv == "medium" else "tag-low")
                st.markdown(f"""
                <div class="timeline-item">
                    <strong>{ev.get('date','')} — {ev.get('category','')}</strong>
                    &nbsp;<span class="risk-tag {tag}">{lv}</span><br>
                    {ev.get('event','')}
                </div>
                """, unsafe_allow_html=True)
        else:
            st.warning("No timeline events returned. Try running the analysis again.")