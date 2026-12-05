import json
import os
import time
import requests
import streamlit as st

st.set_page_config(page_title="Project Sentinel AIOps", layout="wide")
st.title("🛡️ Project Sentinel — Autonomous Self-Healing Operations")

STATE_FILE = "sentinel_state.json"
TARGET_URL = "http://127.0.0.1:8000"

# Sidebar: Demo Chaos Controls
st.sidebar.header("🧪 Failure Simulation Controls")
if st.sidebar.button("💥 Inject Memory Leak / Crash"):
    try:
        requests.post(f"{TARGET_URL}/simulate-failure", timeout=3)
        st.sidebar.warning("Failure injected! Watch Sentinel respond...")
    except requests.exceptions.RequestException:
        st.sidebar.error("Target service is currently restarting or offline.")

if st.sidebar.button("🔄 Refresh Dashboard"):
    st.rerun()

if st.sidebar.button("🧹 Clear Audit Log"):
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            clean_state = json.load(f)
        clean_state["incidents"] = []
        clean_state["pending_approval"] = None
        with open(STATE_FILE, "w") as f:
            json.dump(clean_state, f, indent=2)
    st.rerun()

auto_refresh = st.sidebar.checkbox("⏱️ Auto-Refresh (every 3s)", value=True)

if not os.path.exists(STATE_FILE):
    st.info("Waiting for Sentinel Agent to start collecting telemetry...")
    time.sleep(2)
    st.rerun()

with open(STATE_FILE, "r") as f:
    state = json.load(f)

# Top Status Banner
col1, col2, col3 = st.columns(3)
status = state.get("status", "HEALTHY")
col1.metric("Monitored Service", "Payment Microservice")
col2.metric("System Status", f"{'🟢' if status == 'HEALTHY' else '🔴'} {status}")
col3.metric("Total Incidents Handled", len(state.get("incidents", [])))

# Live Telemetry Gauges (100% pandas-free)
if state.get("metrics"):
    latest = state["metrics"][-1]
    st.subheader(f"📈 Live Infrastructure Telemetry (Updated: {latest['time']})")
    t_col1, t_col2 = st.columns(2)
    with t_col1:
        st.write(f"**CPU Utilization:** `{latest['cpu']}%`")
        st.progress(min(int(latest["cpu"]), 100))
    with t_col2:
        st.write(f"**Memory (RAM) Utilization:** `{latest['ram']}%`")
        st.progress(min(int(latest["ram"]), 100))

# Human-in-the-Loop Approval Gate (if triggered)
if state.get("pending_approval"):
    st.error("⚠️ High-Risk Remediation Requires Human Approval")
    if st.button("✅ Approve & Execute Recovery"):
        try:
            requests.post(f"{TARGET_URL}/recover", timeout=3)
        except requests.exceptions.RequestException:
            pass
        state["pending_approval"] = None
        with open(STATE_FILE, "w") as f:
            json.dump(state, f, indent=2)
        st.success("Recovery approved and executed!")
        st.rerun()

# AI Root Cause & Recovery Feed
st.subheader("🧠 AI Root Cause Analysis & Self-Healing Audit Log")
if not state.get("incidents"):
    st.caption("No anomalies detected yet. System operating within normal parameters.")

for inc in state.get("incidents", []):
    diag = inc["diagnosis"]
    verified = inc.get("verified", False)
    with st.expander(f"[{inc['time']}] {diag['affected_component']} — {inc['action_taken']}", expanded=True):
        st.write(f"**Root Cause:** {diag['root_cause']}")
        st.write(f"**Recommended Action:** `{diag['recommended_action']}` (Risk: `{diag['risk_level']}` | Confidence: `{diag.get('confidence', 'HIGH')}`)")
        st.write(f"**Post-Recovery Verification:** {'✅ Verified Healthy' if verified else '⏳ Pending'}")

if auto_refresh:
    time.sleep(3)
    st.rerun()