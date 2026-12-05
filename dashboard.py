import os
import json
import time
import requests
import streamlit as st

STATE_FILE = "sentinel_state.json"
TARGET_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Project Sentinel | Autonomous AIOps", page_icon="🛡️", layout="wide")

def load_state():
    default_state = {
        "status": "HEALTHY",
        "auto_heal": True,
        "approved_fix": False,
        "pending_incident": None,
        "incidents": []
    }
    if not os.path.exists(STATE_FILE):
        return default_state
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            for k, v in default_state.items():
                data.setdefault(k, v)
            return data
    except Exception:
        return default_state

def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)

state = load_state()

# --- SIDEBAR: GOVERNANCE & MULTI-SCENARIO CHAOS SIMULATOR ---
with st.sidebar:
    st.title("🛡️ Sentinel Controls")
    st.caption("Enterprise AIOps & Self-Healing Engine")
    st.divider()

    st.subheader("⚙️ Remediation Governance")
    auto_heal = st.toggle("Autonomous Self-Healing", value=state.get("auto_heal", True))
    if auto_heal != state.get("auto_heal", True):
        state["auto_heal"] = auto_heal
        save_state(state)
        st.rerun()

    if auto_heal:
        st.success("Mode: **Fully Autonomous** (Zero-touch recovery)")
    else:
        st.warning("Mode: **Human-in-the-Loop** (Pauses for operator approval)")

    st.divider()
    st.subheader("💥 Chaos Engineering Simulator")
    st.caption("Inject live production faults to test Gemini File Search RAG diagnosis:")

    if st.button("💾 Inject Memory Leak (500 OOM)", use_container_width=True):
        requests.post(f"{TARGET_URL}/chaos/memory_leak")
        st.toast("Memory leak injected!", icon="💾")

    if st.button("🗄️ Exhaust DB Conn Pool (503)", use_container_width=True):
        requests.post(f"{TARGET_URL}/chaos/db_pool")
        st.toast("DB connection pool exhausted!", icon="🗄️")

    if st.button("🌐 Upstream Rate-Limit Storm (429)", use_container_width=True):
        requests.post(f"{TARGET_URL}/chaos/rate_limit")
        st.toast("429 API storm triggered!", icon="🌐")

    if st.button("🔐 SSL Certificate Drift (502)", use_container_width=True):
        requests.post(f"{TARGET_URL}/chaos/ssl_drift")
        st.toast("SSL certificate expired!", icon="🔐")

    st.divider()
    if st.button("🧹 Clear Audit History", use_container_width=True):
        state["incidents"] = []
        state["pending_incident"] = None
        save_state(state)
        st.rerun()

# --- MAIN HEADER & KPI METRICS ---
st.title("🛡️ Project Sentinel — Autonomous SRE Command Center")
st.caption("Powered by Google Gemini 3.5 Flash-Lite & 1 GB Enterprise SRE File Search RAG (1.23M+ Telemetry Records)")

incidents = state.get("incidents", [])
avg_mttr = round(sum(i.get("mttr_seconds", 3.2) for i in incidents) / len(incidents), 2) if incidents else 0.0
status = state.get("status", "HEALTHY")

col1, col2, col3, col4 = st.columns(4)
with col1:
    status_display = "🟢 HEALTHY" if status == "HEALTHY" else ("🟡 AWAITING APPROVAL" if status == "AWAITING_APPROVAL" else "🔴 INCIDENT")
    st.metric("Payment Microservice", status_display)
with col2:
    st.metric("Mean Time to Recovery", f"{avg_mttr}s" if incidents else "Ready")
with col3:
    st.metric("Gemini RAG Knowledge Base", "1.23M Records", "25 Archives Indexed")
with col4:
    st.metric("Incidents Auto-Healed", len(incidents))

st.divider()

# --- HUMAN-IN-THE-LOOP APPROVAL BANNER ---
if status == "AWAITING_APPROVAL" and state.get("pending_incident"):
    pending = state["pending_incident"]
    st.warning("### ✋ Human Approval Required Before Executing Production Remediation")
    c1, c2 = st.columns([3, 1])
    with c1:
        st.markdown(f"**Detected Fault:** `{pending['error']}`")
        st.markdown(f"**AI Root Cause:** {pending['root_cause']}")
        st.markdown(f"**Proposed Action:** `{pending['action']}` | **Confidence:** `{pending['confidence']}%`")
        st.caption(f"📚 Grounded Citation: `{pending['source']}`")
    with c2:
        st.write("")
        if st.button("✅ Approve & Execute Fix", type="primary", use_container_width=True):
            state["approved_fix"] = True
            save_state(state)
            st.rerun()
    st.divider()

# --- LIVE AUDIT TRAIL & POST-MORTEM GENERATOR ---
st.subheader("📋 Autonomous Incident Audit Trail & AI Post-Mortems")

if not incidents:
    st.info("✅ All systems nominal. Inject any chaos scenario from the left sidebar to watch Sentinel diagnose and heal in real time.")
else:
    for idx, inc in enumerate(incidents):
        with st.expander(
            f"✅ [{inc['timestamp']}] {inc['error']}  →  Healed in {inc.get('mttr_seconds', 'N/A')}s ({inc.get('mode', 'Autonomous')})",
            expanded=(idx == 0)
        ):
            m1, m2, m3 = st.columns(3)
            m1.markdown(f"**Remediation Executed:**\n`{inc['action']}`")
            m2.markdown(f"**AI Confidence:**\n`{inc.get('confidence', 95)}%`")
            m3.markdown(f"**RAG Grounding Citation:**\n`{inc['source']}`")

            st.markdown(f"**Root Cause Analysis:** {inc['root_cause']}")
            st.markdown("**Executive SRE Post-Mortem:**")
            st.markdown(inc.get("post_mortem", ""))

            post_mortem_md = f"""# SRE Incident Post-Mortem Report
- **Timestamp:** {inc['timestamp']}
- **Service:** payment-api (Port 8000)
- **Triggering Fault:** {inc['error']}
- **Mean Time to Recovery (MTTR):** {inc.get('mttr_seconds', 'N/A')}s ({inc.get('mode', 'Autonomous')})
- **Remediation Executed:** `{inc['action']}`
- **AI Confidence Score:** {inc.get('confidence', 95)}%
- **Grounded Knowledge Base Source:** `{inc['source']}`

## Root Cause Analysis
{inc['root_cause']}

## Summary & Action Items
{inc.get('post_mortem', '')}
"""
            st.download_button(
                label="📄 Download Executive Post-Mortem (.md)",
                data=post_mortem_md,
                file_name=f"sentinel_postmortem_{idx+1}.md",
                mime="text/markdown",
                key=f"dl_{idx}_{inc['timestamp']}"
            )

# Auto-refresh every 2 seconds for live telemetry
time.sleep(2)
st.rerun()