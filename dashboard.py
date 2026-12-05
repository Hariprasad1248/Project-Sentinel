import os
import sys
import time
import html
import requests
import streamlit as st
from google import genai
from google.genai import types
import db

LOCAL_CHAOS_BASE = "http://127.0.0.1:8000"
STORE_ID = os.environ.get("STORE_ID", "fileSearchStores/sentinelenterprisesrearchiv-qp9qy7096vfk")

st.set_page_config(
    page_title="Project Sentinel | Autonomous SRE Command Center",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- VIBRANT COLOURFUL LIGHT THEME & INNOVATIVE UI CSS ---
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

:root {
    --text-primary: #0F172A;
    --text-secondary: #334155;
    --text-muted: #64748B;
    --indigo: #4F46E5;
    --violet: #7C3AED;
    --cyan: #0891B2;
    --emerald: #059669;
    --amber: #D97706;
    --rose: #E11D48;
}

/* Multi-Spectrum Pastel Aurora Canvas */
.stApp {
    background:
        radial-gradient(at 0% 0%, rgba(99, 102, 241, 0.16) 0px, transparent 48%),
        radial-gradient(at 98% 4%, rgba(6, 182, 212, 0.16) 0px, transparent 45%),
        radial-gradient(at 85% 92%, rgba(244, 63, 94, 0.10) 0px, transparent 45%),
        radial-gradient(at 8% 88%, rgba(16, 185, 129, 0.12) 0px, transparent 45%),
        linear-gradient(180deg, #F5F7FF 0%, #F0F9FF 50%, #F8FAFC 100%) !important;
    color: var(--text-primary) !important;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

header[data-testid="stHeader"] {
    background: rgba(245, 247, 255, 0.72) !important;
    backdrop-filter: blur(12px);
}

/* Vibrant Tinted Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #EEF2FF 0%, #F5F3FF 38%, #ECFEFF 75%, #F0FDF4 100%) !important;
    border-right: 1px solid rgba(99, 102, 241, 0.22) !important;
    box-shadow: 6px 0 28px rgba(79, 70, 229, 0.06);
}

section[data-testid="stSidebar"] * {
    color: #0F172A;
}

/* Inputs & Selectors */
.stTextInput input, .stSelectbox div[data-baseweb="select"] > div {
    background: rgba(255, 255, 255, 0.92) !important;
    color: #0F172A !important;
    border: 1.5px solid #C7D2FE !important;
    border-radius: 12px !important;
}

.stTextInput input:focus {
    border-color: #6366F1 !important;
    box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.18) !important;
}

/* Colorful Incident Expanders */
div[data-testid="stExpander"] {
    background: linear-gradient(135deg, rgba(255,255,255,0.96) 0%, rgba(238,242,255,0.75) 100%) !important;
    border: 1.5px solid #C7D2FE !important;
    border-left: 5px solid #10B981 !important;
    border-radius: 16px !important;
    box-shadow: 0 6px 20px rgba(79, 70, 229, 0.06) !important;
    margin-bottom: 0.75rem !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

div[data-testid="stExpander"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 26px rgba(79, 70, 229, 0.11) !important;
}

div[data-testid="stExpander"] summary {
    font-weight: 700 !important;
    color: #0F172A !important;
    padding: 0.8rem 1.05rem !important;
}

/* Colorful Interactive Buttons */
.stButton > button {
    border-radius: 12px !important;
    font-weight: 700 !important;
    border: 1.5px solid #C7D2FE !important;
    background: linear-gradient(135deg, #FFFFFF 0%, #EEF2FF 100%) !important;
    color: #312E81 !important;
    box-shadow: 0 3px 10px rgba(79, 70, 229, 0.08) !important;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
}

.stButton > button:hover {
    background: linear-gradient(135deg, #4F46E5 0%, #06B6D4 100%) !important;
    color: #FFFFFF !important;
    border-color: transparent !important;
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(79, 70, 229, 0.25) !important;
}

.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 50%, #EC4899 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    box-shadow: 0 6px 18px rgba(124, 58, 237, 0.28) !important;
}

.stDownloadButton > button {
    background: linear-gradient(135deg, #059669 0%, #0891B2 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    box-shadow: 0 4px 14px rgba(5, 150, 105, 0.25) !important;
}

/* Vibrant Gradient Hero Banner */
.sentinel-hero {
    background: linear-gradient(125deg, #312E81 0%, #4F46E5 35%, #0284C7 72%, #0D9488 100%);
    border-radius: 22px;
    padding: 1.65rem 2rem;
    margin-bottom: 1.25rem;
    box-shadow: 0 16px 36px -8px rgba(79, 70, 229, 0.32);
    color: #FFFFFF;
    position: relative;
    overflow: hidden;
}

.sentinel-hero::after {
    content: "";
    position: absolute;
    top: -45%;
    right: -10%;
    width: 340px;
    height: 340px;
    background: radial-gradient(circle, rgba(255,255,255,0.22) 0%, transparent 70%);
    border-radius: 50%;
    pointer-events: none;
}

.sentinel-hero-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 1rem;
}

.sentinel-hero-title {
    font-size: 1.85rem;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: -0.025em;
    margin: 0;
    text-shadow: 0 2px 10px rgba(15, 23, 42, 0.2);
}

.sentinel-hero-sub {
    font-size: 0.95rem;
    color: #E0E7FF;
    margin-top: 0.35rem;
    font-weight: 500;
}

.live-pulse-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    background: rgba(255, 255, 255, 0.16);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.35);
    padding: 0.45rem 0.95rem;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 700;
    color: #FFFFFF;
    letter-spacing: 0.04em;
}

.pulse-dot {
    width: 10px;
    height: 10px;
    background: #34D399;
    border-radius: 50%;
    box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.8);
    animation: pulse-ring 1.8s infinite;
}

@keyframes pulse-ring {
    0% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.85); }
    70% { box-shadow: 0 0 0 9px rgba(52, 211, 153, 0); }
    100% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0); }
}

.sentinel-badges {
    display: flex;
    gap: 0.55rem;
    flex-wrap: wrap;
    margin-top: 0.9rem;
}

.s-badge {
    background: rgba(255, 255, 255, 0.18);
    border: 1px solid rgba(255, 255, 255, 0.32);
    color: #FFFFFF;
    font-size: 0.78rem;
    font-weight: 600;
    padding: 0.28rem 0.75rem;
    border-radius: 999px;
}

/* Signature Multi-Color KPI Cards */
.kpi-card {
    border-radius: 18px;
    padding: 1.2rem 1.35rem;
    position: relative;
    overflow: hidden;
    transition: transform 0.22s ease, box-shadow 0.22s ease;
    box-shadow: 0 8px 22px rgba(15, 23, 42, 0.06);
}

.kpi-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 14px 30px rgba(15, 23, 42, 0.11);
}

.kpi-emerald {
    background: linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%);
    border: 1.5px solid #6EE7B7;
}

.kpi-amber {
    background: linear-gradient(135deg, #FFFBEB 0%, #FEF3C7 100%);
    border: 1.5px solid #FCD34D;
}

.kpi-rose {
    background: linear-gradient(135deg, #FFF1F2 0%, #FFE4E6 100%);
    border: 1.5px solid #FDA4AF;
}

.kpi-indigo {
    background: linear-gradient(135deg, #EEF2FF 0%, #E0E7FF 100%);
    border: 1.5px solid #A5B4FC;
}

.kpi-cyan {
    background: linear-gradient(135deg, #ECFEFF 0%, #CFFAFE 100%);
    border: 1.5px solid #67E8F9;
}

.kpi-violet {
    background: linear-gradient(135deg, #F5F3FF 0%, #EDE9FE 100%);
    border: 1.5px solid #C4B5FD;
}

.kpi-label {
    font-size: 0.76rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #334155;
    margin-bottom: 0.35rem;
}

.kpi-value {
    font-size: 1.62rem;
    font-weight: 800;
    color: #0F172A;
    letter-spacing: -0.02em;
    line-height: 1.15;
}

.kpi-sub {
    font-size: 0.78rem;
    font-weight: 700;
    margin-top: 0.5rem;
    display: inline-block;
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.85);
    color: #1E293B;
}

/* Innovative Live Self-Healing Pipeline Bar */
.pipeline-box {
    background: rgba(255, 255, 255, 0.88);
    backdrop-filter: blur(10px);
    border: 1.5px solid #C7D2FE;
    border-radius: 18px;
    padding: 1rem 1.35rem;
    margin: 1rem 0 1.2rem 0;
    box-shadow: 0 6px 20px rgba(79, 70, 229, 0.06);
}

.pipeline-title {
    font-size: 0.78rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #4F46E5;
    margin-bottom: 0.7rem;
}

.pipeline-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.75rem;
}

.pipe-step {
    border-radius: 12px;
    padding: 0.65rem 0.85rem;
    font-size: 0.82rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    gap: 0.5rem;
    border: 1.5px solid #E2E8F0;
    background: #F8FAFC;
    color: #475569;
}

.pipe-active-blue {
    background: linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%);
    border-color: #60A5FA;
    color: #1D4ED8;
}

.pipe-active-amber {
    background: linear-gradient(135deg, #FFFBEB 0%, #FDE68A 100%);
    border-color: #F59E0B;
    color: #92400E;
    box-shadow: 0 0 0 3px rgba(245, 158, 11, 0.18);
}

.pipe-active-emerald {
    background: linear-gradient(135deg, #ECFDF5 0%, #A7F3D0 100%);
    border-color: #10B981;
    color: #065F46;
}

/* Section Headers */
.section-header {
    display: flex;
    align-items: center;
    gap: 0.65rem;
    font-size: 1.25rem;
    font-weight: 800;
    color: #0F172A;
    margin: 0.35rem 0 0.85rem 0;
}

.section-pill {
    background: linear-gradient(135deg, #4F46E5 0%, #06B6D4 100%);
    color: #FFFFFF;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 0.24rem 0.7rem;
    border-radius: 999px;
    letter-spacing: 0.04em;
}

/* Sidebar Brand & Endpoint Chips */
.sidebar-brand {
    background: linear-gradient(135deg, #4F46E5 0%, #0284C7 100%);
    border-radius: 16px;
    padding: 1rem 1.1rem;
    margin-bottom: 0.85rem;
    box-shadow: 0 8px 20px rgba(79, 70, 229, 0.22);
}

.service-chip {
    background: linear-gradient(135deg, #FFFFFF 0%, #F0F9FF 100%);
    border: 1.5px solid #BAE6FD;
    border-left: 4px solid #0284C7;
    border-radius: 12px;
    padding: 0.6rem 0.8rem;
    margin-bottom: 0.5rem;
    box-shadow: 0 2px 8px rgba(2, 132, 199, 0.06);
}

/* Copilot Banner & Chat Messages */
.copilot-banner {
    background: linear-gradient(120deg, #EEF2FF 0%, #F5F3FF 50%, #ECFEFF 100%);
    border: 1.5px solid #C7D2FE;
    border-radius: 16px;
    padding: 0.85rem 1.15rem;
    margin-bottom: 0.75rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.5rem;
}

div[data-testid="stChatMessage"] {
    background: linear-gradient(135deg, #FFFFFF 0%, #F8FAFC 100%) !important;
    border: 1.5px solid #E0E7FF !important;
    border-radius: 16px !important;
    padding: 0.85rem 1.05rem !important;
    box-shadow: 0 4px 14px rgba(79, 70, 229, 0.05) !important;
    margin-bottom: 0.6rem !important;
}

code {
    font-family: 'JetBrains Mono', monospace !important;
    background: linear-gradient(135deg, #EEF2FF 0%, #E0F2FE 100%) !important;
    color: #3730A3 !important;
    padding: 0.18rem 0.45rem !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
}
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_resource
def get_gemini_client():
    return genai.Client()


def ask_sentinel_copilot(question: str, depth: str, recent_incidents: list) -> str:
    depth_rules = {
        "Basic": (
            "Explain in simple, plain English (2–3 short bullet points max). "
            "Avoid deep jargon; focus on what happened and the immediate fix."
        ),
        "Medium": (
            "Provide a clear, practical SRE troubleshooting response (4–5 concise bullet points) "
            "covering root cause, verification step, and exact remediation command."
        ),
        "Advanced": (
            "Provide a deep-dive production SRE/architecture analysis including kernel/network/DB internals, "
            "exact diagnostic commands, configuration tuning parameters, and preventive circuit-breaker patterns."
        ),
    }

    incident_context = ""
    if recent_incidents:
        latest = recent_incidents[0]
        incident_context = (
            f"\nLatest Live Incident in Supabase:\n"
            f"- Service: {latest.get('service_name')} | Error: {latest.get('error_summary')}\n"
            f"- Root Cause: {latest.get('root_cause')} | Fix: {latest.get('recommended_action')} (MTTR: {latest.get('mttr_seconds')}s)\n"
        )

    prompt = f"""You are Project Sentinel's precision SRE & Infrastructure Troubleshooting Copilot.

DOMAIN GUARDRAIL (STRICT):
First, determine if the User Question is related to Site Reliability Engineering (SRE), DevOps, cloud infrastructure, servers, databases, APIs, networking, security, software errors, or system incidents.
- If the question is NOT related to those technical/infrastructure fields (for example: personal names, shopping, general trivia, cooking, sports, entertainment, or casual chitchat), DO NOT use bullet points, DO NOT invent CLI commands, and reply ONLY with this exact polite message:
"Sorry, this application is specifically built for SRE and infrastructure troubleshooting, so I cannot help with that request. Please ask a question related to system errors, servers, databases, or cloud incidents!"

- If the question IS within the SRE/infrastructure domain, answer using the requested depth level below, grounded in the SRE knowledge base archives, with no filler intros.

Answer Depth Level Requested: **{depth}**
Instructions for this level: {depth_rules[depth]}
{incident_context}
User Question: {question}
"""
    try:
        client = get_gemini_client()
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=[
                    types.Tool(
                        file_search=types.FileSearch(
                            file_search_store_names=[STORE_ID]
                        )
                    )
                ],
                temperature=0.1,
            ),
        )
        return response.text or "No response generated."
    except Exception as e:
        return f"⚠️ Copilot error: `{e}`"


cfg = db.get_config()
targets = db.get_targets()

# --- SIDEBAR: GOVERNANCE, LIVE SERVICE REGISTRY & CHAOS SIMULATOR ---
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <div style="font-size:1.18rem; font-weight:800; color:#FFFFFF;">🛡️ Sentinel Control Plane</div>
            <div style="font-size:0.78rem; color:#E0E7FF; margin-top:3px;">Autonomous AIOps & Chaos Studio</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### ⚙️ Remediation Governance")
    auto_heal = st.toggle("Autonomous Self-Healing", value=bool(cfg.get("auto_heal", True)))
    if auto_heal != bool(cfg.get("auto_heal", True)):
        db.update_config({"auto_heal": auto_heal})
        st.rerun()

    if auto_heal:
        st.success("🟢 **Autonomous Mode** — Zero-touch self-healing")
    else:
        st.warning("🟡 **Governance Gate** — Pauses for human approval")

    with st.expander("🔔 On-Call Alert Webhook"):
        hook_input = st.text_input(
            "Slack / Discord Webhook URL",
            value=cfg.get("webhook_url") or "",
            placeholder="https://discord.com/api/webhooks/...",
        )
        if st.button("Save Alert Webhook", use_container_width=True):
            db.update_config({"webhook_url": hook_input.strip()})
            st.toast("Alert webhook saved to Supabase!", icon="🔔")

    st.divider()

    st.markdown("#### 🌐 Monitored Endpoints")
    for t in targets:
        c_name, c_del = st.columns([4, 1])
        safe_name = html.escape(str(t["name"]))
        safe_url = html.escape(str(t["url"]))
        c_name.markdown(
            f"""
            <div class="service-chip">
                <div style="font-weight:700; font-size:0.84rem; color:#0F172A;">🟢 {safe_name}</div>
                <div style="font-family:'JetBrains Mono',monospace; font-size:0.71rem; color:#0369A1; word-break:break-all;">{safe_url}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if not t.get("is_local_chaos"):
            if c_del.button("🗑️", key=f"del_t_{t['id']}", help="Remove service"):
                db.delete_target(t["id"])
                st.rerun()

    with st.expander("➕ Add Real-World URL / API"):
        new_name = st.text_input("Service Name", placeholder="e.g., Auth API / Production Site")
        new_url = st.text_input("Health Endpoint URL", placeholder="https://httpbin.org/status/503")
        new_hook = st.text_input("Remediation Webhook (Optional)", placeholder="https://api.render.com/deploy/srv-...")
        if st.button("Register Service in Supabase", use_container_width=True, type="primary"):
            if new_name and new_url:
                db.add_target(new_name, new_url, new_hook)
                st.toast(f"Added {new_name}!", icon="🌐")
                st.rerun()

    st.divider()

    st.markdown("#### 💥 Chaos Fault Injector")
    st.caption("Trigger realistic production failures:")

    if st.button("💾 Memory Leak (HTTP 500 OOM)", use_container_width=True):
        try:
            requests.post(f"{LOCAL_CHAOS_BASE}/chaos/memory_leak", timeout=3)
            st.toast("Memory leak injected!", icon="💾")
        except Exception as e:
            st.error(f"Local target unreachable: {e}")

    if st.button("🗄️ Exhaust DB Pool (HTTP 503)", use_container_width=True):
        try:
            requests.post(f"{LOCAL_CHAOS_BASE}/chaos/db_pool", timeout=3)
            st.toast("DB connection pool exhausted!", icon="🗄️")
        except Exception as e:
            st.error(f"Local target unreachable: {e}")

    if st.button("🌐 Rate-Limit Storm (HTTP 429)", use_container_width=True):
        try:
            requests.post(f"{LOCAL_CHAOS_BASE}/chaos/rate_limit", timeout=3)
            st.toast("429 API storm triggered!", icon="🌐")
        except Exception as e:
            st.error(f"Local target unreachable: {e}")

    if st.button("🔐 SSL Cert Drift (HTTP 502)", use_container_width=True):
        try:
            requests.post(f"{LOCAL_CHAOS_BASE}/chaos/ssl_drift", timeout=3)
            st.toast("SSL certificate expired!", icon="🔐")
        except Exception as e:
            st.error(f"Local target unreachable: {e}")

    st.divider()
    if st.button("🧹 Clear Supabase Audit History", use_container_width=True):
        db.clear_incidents()
        db.update_config({"pending_incident": None, "status": "HEALTHY"})
        st.rerun()

# --- VIBRANT AURORA HERO HEADER ---
st.markdown(
    """
    <div class="sentinel-hero">
        <div class="sentinel-hero-top">
            <div>
                <div class="sentinel-hero-title">🛡️ Project Sentinel — Autonomous SRE Command Center</div>
                <div class="sentinel-hero-sub">AI-Powered Anomaly Detection, Grounded Root-Cause Reasoning & Zero-Touch Self-Healing</div>
            </div>
            <div class="live-pulse-pill">
                <span class="pulse-dot"></span>
                <span>SENTINEL AGENT ONLINE</span>
            </div>
        </div>
        <div class="sentinel-badges">
            <span class="s-badge">✨ Gemini 3.5 Flash-Lite Engine</span>
            <span class="s-badge">📚 1.23M+ SRE Knowledge Records</span>
            <span class="s-badge">🗄️ Supabase PostgreSQL Cloud Sync</span>
            <span class="s-badge">⚡ Autonomous Post-Mortem Generator</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# --- LIVE TELEMETRY & PIPELINE SECTION ---
def live_telemetry_section():
    live_cfg = db.get_config()
    live_targets = db.get_targets()
    incidents = db.get_incidents(limit=30)

    avg_mttr = (
        round(sum(float(i.get("mttr_seconds", 3.0)) for i in incidents) / len(incidents), 2)
        if incidents
        else 0.0
    )
    status = live_cfg.get("status", "HEALTHY")

    if status == "HEALTHY":
        status_label = "ALL HEALTHY"
        status_dot = "🟢"
        health_card_cls = "kpi-emerald"
    elif status == "AWAITING_APPROVAL":
        status_label = "APPROVAL GATED"
        status_dot = "🟡"
        health_card_cls = "kpi-amber"
    else:
        status_label = "INCIDENT ACTIVE"
        status_dot = "🔴"
        health_card_cls = "kpi-rose"

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(
            f"""
            <div class="kpi-card {health_card_cls}">
                <div class="kpi-label">Fleet Health Status</div>
                <div class="kpi-value">{status_dot} {status_label}</div>
                <span class="kpi-sub">🌐 {len(live_targets)} Active Endpoints</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        mttr_val = f"{avg_mttr}s" if incidents else "Standby"
        st.markdown(
            f"""
            <div class="kpi-card kpi-indigo">
                <div class="kpi-label">Mean Time to Recovery</div>
                <div class="kpi-value">⚡ {mttr_val}</div>
                <span class="kpi-sub">🎯 Autonomous SLA &lt; 10s</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            """
            <div class="kpi-card kpi-cyan">
                <div class="kpi-label">Gemini File Search RAG</div>
                <div class="kpi-value">📚 1.23M Records</div>
                <span class="kpi-sub">☁️ 25 Enterprise Archives</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col4:
        st.markdown(
            f"""
            <div class="kpi-card kpi-violet">
                <div class="kpi-label">Supabase Audit Trail</div>
                <div class="kpi-value">✅ {len(incidents)} Resolved</div>
                <span class="kpi-sub">🗄️ PostgreSQL Synced</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # --- INNOVATIVE AUTONOMOUS PIPELINE VISUALIZER ---
    s1_cls = "pipe-active-blue"
    s2_cls = "pipe-active-amber" if status != "HEALTHY" else "pipe-active-emerald"
    s3_cls = "pipe-active-amber" if status == "AWAITING_APPROVAL" else ("pipe-active-emerald" if incidents else "pipe-active-blue")
    s4_cls = "pipe-active-amber" if status == "AWAITING_APPROVAL" else "pipe-active-emerald"

    st.markdown(
        f"""
        <div class="pipeline-box">
            <div class="pipeline-title">🔄 Live Autonomous AIOps Healing Pipeline</div>
            <div class="pipeline-grid">
                <div class="pipe-step {s1_cls}">1️⃣ Continuous HTTP Telemetry Probe</div>
                <div class="pipe-step {s2_cls}">2️⃣ Fault & Latency Anomaly Guard</div>
                <div class="pipe-step {s3_cls}">3️⃣ Gemini 1.23M RAG Root-Cause AI</div>
                <div class="pipe-step {s4_cls}">4️⃣ Auto-Heal & Supabase Post-Mortem</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if status == "AWAITING_APPROVAL" and live_cfg.get("pending_incident"):
        pending = live_cfg["pending_incident"]
        st.warning(f"### ✋ Human Approval Required — {pending.get('service_name', 'Service')}")
        c1, c2 = st.columns([3, 1])
        with c1:
            st.markdown(f"**Target:** `{pending.get('target_url', '')}` | **Fault:** `{pending.get('error', '')}`")
            st.markdown(f"**AI Root Cause:** {pending.get('root_cause', '')}")
            st.markdown(
                f"**Proposed Action:** `{pending.get('action', '')}` | **Confidence:** `{pending.get('confidence', 95)}%`"
            )
            st.caption(f"📚 Grounded Citation: `{pending.get('source', '')}`")
        with c2:
            st.write("")
            if st.button("✅ Approve & Execute Fix", type="primary", use_container_width=True):
                db.update_config({"approved_fix": True})
                st.rerun()
        st.divider()

    st.markdown(
        """
        <div class="section-header">
            <span>📋 Incident Audit Trail & AI Post-Mortems</span>
            <span class="section-pill">LIVE TELEMETRY</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not incidents:
        st.info(
            "✅ All monitored endpoints nominal. Trigger a chaos fault from the left sidebar (or add a failing endpoint URL) to watch Sentinel diagnose, heal, and log a post-mortem."
        )
    else:
        for idx, inc in enumerate(incidents[:5]):
            ts = str(inc.get("created_at", ""))[:19].replace("T", " ")
            svc = inc.get("service_name", "Service")
            err = inc.get("error_summary", "Anomaly")
            action = inc.get("recommended_action", "AUTO_RECOVERY")
            root_cause = inc.get("root_cause", "")
            source = inc.get("cited_source", "enterprise_sre_archive")
            confidence = inc.get("confidence", 95)
            mttr = inc.get("mttr_seconds", "N/A")
            mode = inc.get("healing_mode", "Autonomous")
            post_mortem = inc.get("post_mortem", "")

            with st.expander(
                f"✅ [{ts} UTC]  {svc}  •  {err}  →  Healed in {mttr}s ({mode})",
                expanded=(idx == 0),
            ):
                m1, m2, m3 = st.columns(3)
                m1.markdown(f"**Remediation Executed**\n`{action}`")
                m2.markdown(f"**AI Confidence Score**\n`{confidence}%`")
                m3.markdown(f"**RAG Grounding Source**\n`{source}`")

                st.markdown(f"**Root Cause Analysis:** {root_cause}")
                st.markdown("**Executive SRE Post-Mortem:**")
                st.markdown(post_mortem)

                post_mortem_md = f"""# SRE Incident Post-Mortem Report
- **Timestamp (UTC):** {ts}
- **Service:** {svc} (`{inc.get('target_url', '')}`)
- **Triggering Fault:** {err}
- **Mean Time to Recovery (MTTR):** {mttr}s ({mode})
- **Remediation Executed:** `{action}`
- **AI Confidence Score:** {confidence}%
- **Grounded Knowledge Base Source:** `{source}`

## Root Cause Analysis
{root_cause}

## Summary & Action Items
{post_mortem}
"""
                st.download_button(
                    label="📄 Download Executive Post-Mortem (.md)",
                    data=post_mortem_md,
                    file_name=f"sentinel_postmortem_{inc.get('id', idx+1)}.md",
                    mime="text/markdown",
                    key=f"dl_{inc.get('id', idx)}",
                )


# Cross-platform live refresh (@st.fragment on Linux/Render, safe rerun on Windows)
_use_fragment = not sys.platform.startswith("win")
if _use_fragment:
    live_telemetry_section = st.fragment(run_every="3s")(live_telemetry_section)

live_telemetry_section()

st.divider()

# --- COLOURFUL SRE TROUBLESHOOTING COPILOT (BASIC / MEDIUM / ADVANCED) ---
st.markdown(
    """
    <div class="section-header">
        <span>💬 Sentinel SRE Troubleshooting Copilot</span>
        <span class="section-pill">1.23M RAG GROUNDED</span>
    </div>
    <div class="copilot-banner">
        <div style="font-size:0.86rem; font-weight:600; color:#1E1B4B;">
            🎯 <b>Adaptive Technical Depth:</b> Choose <b>Basic</b> (plain summary), <b>Medium</b> (SRE runbook steps), or <b>Advanced</b> (kernel/DB internals).
        </div>
        <div style="font-size:0.76rem; font-weight:700; color:#4F46E5;">
            🛡️ Domain-Guarded AI
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

head_col, clear_col = st.columns([4, 1])
with head_col:
    answer_level = st.radio(
        "Select Answer Depth Level:",
        options=["Basic", "Medium", "Advanced"],
        index=1,
        horizontal=True,
    )
with clear_col:
    st.write("")
    if st.button("🗑️ Reset Chat", use_container_width=True):
        st.session_state["chat_messages"] = []
        st.rerun()

# One-click quick troubleshooting prompt chips
q1, q2, q3, q4 = st.columns(4)
quick_prompt = None
if q1.button("🗄️ Fix HTTP 503 DB Pool", use_container_width=True):
    quick_prompt = "How do I diagnose and fix HTTP 503 PostgreSQL connection pool exhaustion?"
if q2.button("💾 Mitigate Python OOM 500", use_container_width=True):
    quick_prompt = "What causes Python heap OutOfMemoryError 500 crashes and how do we prevent them?"
if q3.button("🌐 Handle 429 Rate Storm", use_container_width=True):
    quick_prompt = "Best SRE patterns to recover from upstream payment gateway HTTP 429 rate-limit storms?"
if q4.button("🔐 Prevent SSL Drift 502", use_container_width=True):
    quick_prompt = "How do we automate mTLS/SSL certificate rotation to prevent HTTP 502 outages?"

if "chat_messages" not in st.session_state:
    st.session_state["chat_messages"] = [
        {
            "role": "assistant",
            "content": "Welcome to **Sentinel Copilot**! Click a quick scenario above or type any infrastructure, database, API, or outage question below.",
        }
    ]

chat_box = st.container(height=340)
with chat_box:
    for msg in st.session_state["chat_messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

typed_prompt = st.chat_input("Ask an SRE question (e.g., How do I resolve HTTP 503 DB connection pool exhaustion?)")
active_prompt = quick_prompt or typed_prompt

if active_prompt:
    st.session_state["chat_messages"].append({"role": "user", "content": f"**[{answer_level}]** {active_prompt}"})
    with chat_box:
        with st.chat_message("user"):
            st.markdown(f"**[{answer_level}]** {active_prompt}")
        with st.chat_message("assistant"):
            with st.spinner(f"Searching 1.23M SRE records ({answer_level} mode)..."):
                reply = ask_sentinel_copilot(active_prompt, answer_level, db.get_incidents(limit=3))
                formatted_reply = f"**[{answer_level} Level]**\n\n{reply}"
                st.markdown(formatted_reply)
    st.session_state["chat_messages"].append({"role": "assistant", "content": formatted_reply})
    st.rerun()

if not _use_fragment:
    time.sleep(3)
    st.rerun()