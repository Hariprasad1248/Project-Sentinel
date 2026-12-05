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

# --- EXECUTIVE LIGHT THEME & DECORATIVE CSS ---
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
    --bg-main: #F4F7FB;
    --bg-card: #FFFFFF;
    --bg-sidebar: #FFFFFF;
    --text-primary: #0F172A;
    --text-secondary: #475569;
    --text-muted: #64748B;
    --accent-indigo: #4F46E5;
    --accent-blue: #0284C7;
    --accent-emerald: #059669;
    --accent-amber: #D97706;
    --accent-rose: #E11D48;
    --border-light: #E2E8F0;
    --shadow-sm: 0 1px 3px rgba(15, 23, 42, 0.05), 0 1px 2px rgba(15, 23, 42, 0.03);
    --shadow-md: 0 10px 25px -5px rgba(15, 23, 42, 0.06), 0 4px 10px -2px rgba(15, 23, 42, 0.03);
}

/* Global App Background & Typography */
.stApp {
    background: radial-gradient(circle at 12% 0%, #EEF2FF 0%, #F4F7FB 38%, #F8FAFC 100%) !important;
    color: var(--text-primary) !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

header[data-testid="stHeader"] {
    background: rgba(244, 247, 251, 0.85) !important;
    backdrop-filter: blur(10px);
}

/* Sidebar Styling */
section[data-testid="stSidebar"] {
    background-color: var(--bg-sidebar) !important;
    border-right: 1px solid var(--border-light) !important;
    box-shadow: 4px 0 20px rgba(15, 23, 42, 0.02);
}

section[data-testid="stSidebar"] * {
    color: var(--text-primary);
}

/* Force light clean inputs, expanders, and buttons */
.stTextInput input, .stSelectbox div[data-baseweb="select"] > div {
    background-color: #F8FAFC !important;
    color: #0F172A !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 10px !important;
}

.stTextInput input:focus {
    border-color: var(--accent-indigo) !important;
    box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.12) !important;
}

div[data-testid="stExpander"] {
    background-color: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 14px !important;
    box-shadow: var(--shadow-sm) !important;
    margin-bottom: 0.65rem !important;
    overflow: hidden;
}

div[data-testid="stExpander"] summary {
    font-weight: 600 !important;
    color: #0F172A !important;
    padding: 0.75rem 1rem !important;
}

/* Buttons */
.stButton > button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    border: 1px solid #E2E8F0 !important;
    background-color: #FFFFFF !important;
    color: #1E293B !important;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04) !important;
    transition: all 0.18s ease !important;
}

.stButton > button:hover {
    border-color: #4F46E5 !important;
    color: #4F46E5 !important;
    background-color: #EEF2FF !important;
    transform: translateY(-1px);
}

.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #4F46E5 0%, #2563EB 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    box-shadow: 0 4px 12px rgba(79, 70, 229, 0.25) !important;
}

.stDownloadButton > button {
    background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}

/* Hero Header Banner */
.sentinel-hero {
    background: linear-gradient(125deg, #FFFFFF 0%, #EEF2FF 55%, #E0F2FE 100%);
    border: 1px solid #E2E8F0;
    border-left: 6px solid #4F46E5;
    border-radius: 18px;
    padding: 1.4rem 1.75rem;
    margin-bottom: 1.25rem;
    box-shadow: var(--shadow-md);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 1rem;
}

.sentinel-hero-title {
    font-size: 1.75rem;
    font-weight: 800;
    color: #0F172A;
    letter-spacing: -0.025em;
    margin: 0;
    line-height: 1.2;
}

.sentinel-hero-sub {
    font-size: 0.92rem;
    color: #475569;
    margin-top: 0.35rem;
    font-weight: 500;
}

.sentinel-badges {
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
    margin-top: 0.65rem;
}

.s-badge {
    background: rgba(255, 255, 255, 0.9);
    border: 1px solid #CBD5E1;
    color: #334155;
    font-size: 0.76rem;
    font-weight: 600;
    padding: 0.24rem 0.65rem;
    border-radius: 999px;
}

/* KPI Cards */
.kpi-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 16px;
    padding: 1.1rem 1.25rem;
    box-shadow: var(--shadow-sm);
    position: relative;
    overflow: hidden;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.kpi-card:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-md);
}

.kpi-top-bar {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 4px;
}

.kpi-label {
    font-size: 0.78rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #64748B;
    margin-bottom: 0.35rem;
}

.kpi-value {
    font-size: 1.55rem;
    font-weight: 800;
    color: #0F172A;
    letter-spacing: -0.02em;
    line-height: 1.15;
}

.kpi-sub {
    font-size: 0.8rem;
    font-weight: 600;
    margin-top: 0.4rem;
    display: inline-block;
    padding: 0.15rem 0.55rem;
    border-radius: 999px;
}

/* Section Headers */
.section-header {
    display: flex;
    align-items: center;
    gap: 0.55rem;
    font-size: 1.2rem;
    font-weight: 700;
    color: #0F172A;
    margin: 0.4rem 0 0.75rem 0;
}

.section-pill {
    background: #EEF2FF;
    color: #4F46E5;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 0.2rem 0.6rem;
    border-radius: 999px;
    border: 1px solid #C7D2FE;
}

/* Sidebar Brand Box */
.sidebar-brand {
    background: linear-gradient(135deg, #EEF2FF 0%, #F0F9FF 100%);
    border: 1px solid #C7D2FE;
    border-radius: 14px;
    padding: 0.9rem 1rem;
    margin-bottom: 0.75rem;
}

.service-chip {
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 0.55rem 0.75rem;
    margin-bottom: 0.45rem;
}

/* Chat Styling */
div[data-testid="stChatMessage"] {
    background-color: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 14px !important;
    padding: 0.8rem 1rem !important;
    box-shadow: var(--shadow-sm) !important;
    margin-bottom: 0.55rem !important;
}

code {
    font-family: 'JetBrains Mono', monospace !important;
    background-color: #F1F5F9 !important;
    color: #4338CA !important;
    padding: 0.15rem 0.4rem !important;
    border-radius: 6px !important;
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
            <div style="font-size:1.15rem; font-weight:800; color:#0F172A;">🛡️ Sentinel Control Plane</div>
            <div style="font-size:0.78rem; color:#475569; margin-top:2px;">Supabase-Backed Autonomous AIOps</div>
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
        st.success("🟢 **Fully Autonomous** (Zero-touch recovery)")
    else:
        st.warning("🟡 **Human-in-the-Loop** (Approval gated)")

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
                <div style="font-family:'JetBrains Mono',monospace; font-size:0.72rem; color:#475569; word-break:break-all;">{safe_url}</div>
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
    st.caption("Simulate production outages on local Payment API:")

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

# --- DECORATIVE HERO HEADER ---
st.markdown(
    """
    <div class="sentinel-hero">
        <div>
            <div class="sentinel-hero-title">🛡️ Project Sentinel — Autonomous SRE Command Center</div>
            <div class="sentinel-hero-sub">Real-Time Anomaly Detection, Grounded Root-Cause Reasoning & Self-Healing Orchestration</div>
            <div class="sentinel-badges">
                <span class="s-badge">✨ Gemini 3.5 Flash-Lite</span>
                <span class="s-badge">📚 1.23M+ SRE Archive Records</span>
                <span class="s-badge">🗄️ Supabase PostgreSQL Sync</span>
                <span class="s-badge">⚡ Zero-Touch Remediation</span>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# --- LIVE TELEMETRY SECTION ---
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
        status_bar = "#10B981"
        status_pill_bg = "#ECFDF5"
        status_pill_fg = "#047857"
    elif status == "AWAITING_APPROVAL":
        status_label = "APPROVAL GATED"
        status_dot = "🟡"
        status_bar = "#F59E0B"
        status_pill_bg = "#FFFBEB"
        status_pill_fg = "#B45309"
    else:
        status_label = "INCIDENT ACTIVE"
        status_dot = "🔴"
        status_bar = "#EF4444"
        status_pill_bg = "#FEF2F2"
        status_pill_fg = "#B91C1C"

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-top-bar" style="background:{status_bar};"></div>
                <div class="kpi-label">Fleet Health Status</div>
                <div class="kpi-value">{status_dot} {status_label}</div>
                <span class="kpi-sub" style="background:{status_pill_bg}; color:{status_pill_fg};">
                    {len(live_targets)} Active Endpoints
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        mttr_val = f"{avg_mttr}s" if incidents else "Standby"
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-top-bar" style="background:#4F46E5;"></div>
                <div class="kpi-label">Mean Time to Recovery</div>
                <div class="kpi-value">⚡ {mttr_val}</div>
                <span class="kpi-sub" style="background:#EEF2FF; color:#4338CA;">
                    Autonomous SLA Target &lt; 10s
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            """
            <div class="kpi-card">
                <div class="kpi-top-bar" style="background:#0284C7;"></div>
                <div class="kpi-label">Gemini File Search RAG</div>
                <div class="kpi-value">📚 1.23M Records</div>
                <span class="kpi-sub" style="background:#F0F9FF; color:#0369A1;">
                    25 Indexed Cloud Archives
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col4:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-top-bar" style="background:#7C3AED;"></div>
                <div class="kpi-label">Supabase Audit Trail</div>
                <div class="kpi-value">✅ {len(incidents)} Resolved</div>
                <span class="kpi-sub" style="background:#F5F3FF; color:#6D28D9;">
                    PostgreSQL Cloud Synced
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")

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
            "✅ All monitored endpoints nominal. Inject a chaos fault from the sidebar (or register a failing URL) to watch Sentinel diagnose, heal, and log an executive post-mortem."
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

# --- MINI SRE TROUBLESHOOTING CHATBOT (BASIC / MEDIUM / ADVANCED) ---
st.markdown(
    """
    <div class="section-header">
        <span>💬 Sentinel SRE Troubleshooting Copilot</span>
        <span class="section-pill">1.23M RAG GROUNDED</span>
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
        help="Basic: plain summary | Medium: practical SRE steps | Advanced: deep kernel/infra internals & tuning",
    )
with clear_col:
    st.write("")
    if st.button("🗑️ Reset Chat", use_container_width=True):
        st.session_state["chat_messages"] = []
        st.rerun()

if "chat_messages" not in st.session_state:
    st.session_state["chat_messages"] = [
        {
            "role": "assistant",
            "content": "Welcome to **Sentinel Copilot**. Ask any infrastructure, database, API, or outage troubleshooting question—choose **Basic**, **Medium**, or **Advanced** above to tailor technical depth.",
        }
    ]

chat_box = st.container(height=340)
with chat_box:
    for msg in st.session_state["chat_messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

if user_prompt := st.chat_input("Ask an SRE question (e.g., How do I resolve HTTP 503 DB connection pool exhaustion?)"):
    st.session_state["chat_messages"].append({"role": "user", "content": f"**[{answer_level}]** {user_prompt}"})
    with chat_box:
        with st.chat_message("user"):
            st.markdown(f"**[{answer_level}]** {user_prompt}")
        with st.chat_message("assistant"):
            with st.spinner(f"Searching 1.23M SRE records ({answer_level} mode)..."):
                reply = ask_sentinel_copilot(user_prompt, answer_level, db.get_incidents(limit=3))
                formatted_reply = f"**[{answer_level} Level]**\n\n{reply}"
                st.markdown(formatted_reply)
    st.session_state["chat_messages"].append({"role": "assistant", "content": formatted_reply})
    st.rerun()

if not _use_fragment:
    time.sleep(3)
    st.rerun()