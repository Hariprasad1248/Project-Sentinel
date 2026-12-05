import os
import html
import threading
import psutil
import requests
import streamlit as st
from urllib.parse import urlparse
from google import genai
from google.genai import types
import db
import security_scanner

LOCAL_CHAOS_BASE = "http://127.0.0.1:8000"
STORE_ID = os.environ.get("STORE_ID", "fileSearchStores/sentinelenterprisesrearchiv-qp9qy7096vfk")

st.set_page_config(
    page_title="Project Sentinel | SRE & Security Command Center",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- STATIC WARM BISCUIT & TOASTED CREAM THEME (NO ANIMATIONS OR THEME SHIFTING) ---
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

html, body, .stApp, [data-testid="stAppViewContainer"] {
    background-color: #EFE6D8 !important;
    background-image: none !important;
    color: #2C221E !important;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

header[data-testid="stHeader"] {
    background-color: #EFE6D8 !important;
}

section[data-testid="stSidebar"] {
    background-color: #E6DAC8 !important;
    background-image: none !important;
    border-right: 1px solid #CBB99E !important;
}

section[data-testid="stSidebar"] * {
    color: #2C221E !important;
}

.stTextInput input, .stSelectbox div[data-baseweb="select"] > div {
    background-color: #F7F1E5 !important;
    color: #2C221E !important;
    border: 1px solid #C8B79E !important;
    border-radius: 10px !important;
}

div[data-testid="stExpander"], div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #F7F1E5 !important;
    border: 1px solid #D0C0A8 !important;
    border-radius: 12px !important;
}

.stButton > button {
    border-radius: 10px !important;
    font-weight: 700 !important;
    border: 1px solid #C8B69B !important;
    background-color: #F7F1E5 !important;
    color: #2C221E !important;
    transition: none !important;
}

.stButton > button:hover {
    background-color: #E8DCC8 !important;
    color: #2C221E !important;
    border-color: #B84A27 !important;
}

.stButton > button[kind="primary"] {
    background-color: #B84A27 !important;
    color: #FFFBF5 !important;
    border: none !important;
}

.stButton > button[kind="primary"]:hover {
    background-color: #9A3412 !important;
    color: #FFFBF5 !important;
}

.stDownloadButton > button {
    background-color: #2F6F4E !important;
    color: #FFFBF5 !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
}

.sentinel-header {
    background-color: #3A2A24;
    border: 1px solid #6E5244;
    border-radius: 14px;
    padding: 1.25rem 1.6rem;
    margin-bottom: 1.1rem;
    color: #FDF8F0;
}

.sentinel-header-title {
    font-size: 1.65rem;
    font-weight: 800;
    color: #FDF8F0;
    margin: 0;
}

.sentinel-header-sub {
    font-size: 0.9rem;
    color: #EADBC8;
    margin-top: 0.25rem;
}

.kpi-card {
    background-color: #F7F1E5;
    border: 1px solid #D0C0A8;
    border-radius: 12px;
    padding: 1rem 1.2rem;
}

.kpi-label {
    font-size: 0.74rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #574940;
    margin-bottom: 0.3rem;
}

.kpi-value {
    font-size: 1.45rem;
    font-weight: 800;
    color: #2C221E;
}

.kpi-sub {
    font-size: 0.76rem;
    font-weight: 600;
    color: #574940;
    margin-top: 0.3rem;
}

.service-chip {
    background-color: #F7F1E5;
    border: 1px solid #CBB99E;
    border-left: 4px solid #25637A;
    border-radius: 10px;
    padding: 0.5rem 0.75rem;
    margin-bottom: 0.45rem;
}

div[data-testid="stChatMessage"] {
    background-color: #F7F1E5 !important;
    border: 1px solid #D3C3AB !important;
    border-radius: 12px !important;
}

code {
    font-family: 'JetBrains Mono', monospace !important;
    background-color: #EAE0CF !important;
    color: #8C3B1E !important;
    padding: 0.14rem 0.38rem !important;
    border-radius: 5px !important;
}
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_resource
def get_gemini_client():
    return genai.Client()


@st.cache_resource
def start_background_sentinel_agent():
    """Spawns sentinel_agent.run_sentinel() once inside a singleton daemon thread."""
    import sentinel_agent
    t = threading.Thread(target=sentinel_agent.run_sentinel, daemon=True, name="SentinelBackgroundAgent")
    t.start()
    return True


start_background_sentinel_agent()


def ask_sentinel_copilot(question: str, depth: str, recent_incidents: list) -> str:
    sre_keywords = {
        "error", "http", "500", "502", "503", "429", "404", "504", "db", "database",
        "postgres", "pool", "memory", "oom", "leak", "cpu", "ram", "disk", "latency",
        "timeout", "ssl", "tls", "cert", "api", "gateway", "server", "pod", "k8s",
        "kubernetes", "docker", "container", "nginx", "redis", "kafka", "network",
        "dns", "incident", "outage", "deploy", "crash", "restart", "log", "sre",
        "devops", "cloud", "aws", "gcp", "render", "supabase", "sentinel", "fix",
        "troubleshoot", "debug", "rate", "limit", "circuit", "breaker", "scale",
        "microservice", "endpoint", "service", "port", "connection", "exception",
        "vulnerability", "cve", "xss", "sqli", "injection", "csp", "hsts", "pdf", "csv",
    }
    q_words = set(question.lower().replace("?", "").replace(",", "").replace(".", "").split())
    if not (q_words & sre_keywords):
        return (
            "Sorry, this application is specifically built for SRE and infrastructure "
            "troubleshooting, so I cannot help with that request. Please ask a question "
            "related to system errors, servers, databases, or cloud incidents!"
        )

    depth_rules = {
        "Basic": "Explain in simple, plain English (2–3 short bullet points max).",
        "Medium": "Provide a clear, practical SRE troubleshooting response (4–5 concise bullet points) with root cause and fix.",
        "Advanced": "Provide a deep-dive production SRE/security analysis with exact diagnostic commands and hardening steps.",
    }

    incident_context = ""
    if recent_incidents:
        latest = recent_incidents[0]
        incident_context = (
            f"\nLatest Incident:\n"
            f"- Service: {latest.get('service_name')} | Error: {latest.get('error_summary')}\n"
            f"- Root Cause: {latest.get('root_cause')} | Fix: {latest.get('recommended_action')}\n"
        )

    prompt = f"""You are Project Sentinel's SRE & Security Troubleshooting Copilot.
Answer Depth Level: **{depth}** ({depth_rules[depth]})
{incident_context}
User Question: {question}
"""
    try:
        response = get_gemini_client().models.generate_content(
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

# --- SIDEBAR: GOVERNANCE, MONITORED ENDPOINTS & CHAOS SIMULATOR ---
with st.sidebar:
    st.markdown("### 🛡️ Sentinel Control Plane")

    auto_heal = st.toggle("Autonomous Self-Healing", value=bool(cfg.get("auto_heal", True)))
    if auto_heal != bool(cfg.get("auto_heal", True)):
        db.update_config({"auto_heal": auto_heal})
        st.rerun()

    if auto_heal:
        st.success("🟢 Autonomous Mode Active")
    else:
        st.warning("🟡 Approval Gate Active")

    cpu_now = psutil.cpu_percent(interval=0.1)
    ram_now = psutil.virtual_memory().percent
    st.caption(f"🖥️ Host CPU: **{cpu_now:.1f}%** • RAM: **{ram_now:.1f}%**")

    st.divider()

    st.markdown("#### 🌐 Monitored Endpoints")
    for t in targets:
        c_name, c_del = st.columns([4, 1])
        safe_name = html.escape(str(t["name"]))
        safe_url = html.escape(str(t["url"]))
        c_name.markdown(
            f"""
            <div class="service-chip">
                <div style="font-weight:700; font-size:0.83rem;">🟢 {safe_name}</div>
                <div style="font-family:'JetBrains Mono',monospace; font-size:0.70rem; color:#25637A; word-break:break-all;">{safe_url}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if not t.get("is_local_chaos"):
            if c_del.button("🗑️", key=f"del_t_{t['id']}", help="Remove endpoint"):
                db.delete_target(t["id"])
                st.rerun()

    add_url = st.text_input("Add Endpoint to Watch", placeholder="https://api.example.com/health")
    if st.button("➕ Watch Endpoint", use_container_width=True):
        raw = add_url.strip().strip("[]()\"' ")
        if raw:
            clean_url = raw if raw.startswith(("http://", "https://")) else f"https://{raw}"
            try:
                auto_name = urlparse(clean_url).netloc or clean_url
                db.add_target(auto_name, clean_url, "")
                st.rerun()
            except ValueError:
                st.error("Invalid URL format.")

    st.divider()

    st.markdown("#### 💥 Local Chaos Faults")
    if st.button("💾 Memory Leak (500)", use_container_width=True):
        try:
            requests.post(f"{LOCAL_CHAOS_BASE}/chaos/memory_leak", timeout=3)
            st.toast("Memory leak injected!", icon="💾")
        except Exception as e:
            st.error(f"Local target unreachable: {e}")

    if st.button("🗄️ Exhaust DB Pool (503)", use_container_width=True):
        try:
            requests.post(f"{LOCAL_CHAOS_BASE}/chaos/db_pool", timeout=3)
            st.toast("DB pool exhausted!", icon="🗄️")
        except Exception as e:
            st.error(f"Local target unreachable: {e}")

    if st.button("🌐 Rate-Limit Storm (429)", use_container_width=True):
        try:
            requests.post(f"{LOCAL_CHAOS_BASE}/chaos/rate_limit", timeout=3)
            st.toast("429 storm triggered!", icon="🌐")
        except Exception as e:
            st.error(f"Local target unreachable: {e}")

    if st.button("🔐 SSL Cert Drift (502)", use_container_width=True):
        try:
            requests.post(f"{LOCAL_CHAOS_BASE}/chaos/ssl_drift", timeout=3)
            st.toast("SSL drift triggered!", icon="🔐")
        except Exception as e:
            st.error(f"Local target unreachable: {e}")

    st.divider()
    if st.button("🧹 Clear Incident History", use_container_width=True):
        db.clear_incidents()
        db.update_config({"pending_incident": None, "status": "HEALTHY"})
        st.rerun()

# --- STATIC HEADER ---
st.markdown(
    """
    <div class="sentinel-header">
        <div class="sentinel-header-title">🛡️ Project Sentinel — SRE & Security Command Center</div>
        <div class="sentinel-header-sub">Background Anomaly Detection, Permission-Gated Auto-Repair & Multi-Target Vulnerability Auditor</div>
    </div>
    """,
    unsafe_allow_html=True,
)


# --- LIVE TELEMETRY & PERMISSION GATE ---
@st.fragment(run_every="3s")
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
        status_text = "🟢 ALL HEALTHY"
    elif status == "AWAITING_APPROVAL":
        status_text = "🟡 APPROVAL REQUIRED"
    else:
        status_text = "🔴 INCIDENT ACTIVE"

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Fleet Status</div>
                <div class="kpi-value">{status_text}</div>
                <div class="kpi-sub">{len(live_targets)} Active Endpoints</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        mttr_val = f"⚡ {avg_mttr}s" if incidents else "Standby"
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Mean Time to Recovery</div>
                <div class="kpi-value">{mttr_val}</div>
                <div class="kpi-sub">Target SLA &lt; 10s</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            """
            <div class="kpi-card">
                <div class="kpi-label">RAG Knowledge Base</div>
                <div class="kpi-value">📚 1.23M Records</div>
                <div class="kpi-sub">Gemini 3.5 Flash-Lite</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col4:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">Resolved Audits</div>
                <div class="kpi-value">✅ {len(incidents)} Logged</div>
                <div class="kpi-sub">Supabase Synced</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")

    if status == "AWAITING_APPROVAL" and live_cfg.get("pending_incident"):
        pending = live_cfg["pending_incident"]
        with st.container(border=True):
            st.warning(f"### ✋ Permission Required — {pending.get('service_name', 'Service')}")
            st.markdown(f"**Target:** `{pending.get('target_url', '')}` | **Fault:** `{pending.get('error', '')}`")
            st.markdown(f"**Root Cause:** {pending.get('root_cause', '')}")
            st.markdown(
                f"**Proposed Action:** `{pending.get('action', '')}` | **Confidence:** `{pending.get('confidence', 95)}%`"
            )
            if pending.get("post_mortem"):
                st.markdown("**Full Diagnostic Report:**")
                st.markdown(pending["post_mortem"])

            b1, b2 = st.columns(2)
            with b1:
                if st.button("✅ Grant Permission & Solve Now", type="primary", use_container_width=True):
                    db.update_config({"approved_fix": True})
                    st.toast("Permission granted! Solving issue...", icon="🛠️")
                    st.rerun()
            with b2:
                if st.button("❌ Dismiss (Normal Activity)", use_container_width=True):
                    db.update_config({"status": "HEALTHY", "approved_fix": False, "pending_incident": None})
                    st.rerun()
        st.divider()

    st.subheader("📋 Incident Audit Trail & Post-Mortems")

    if not incidents:
        st.info("No active incidents. System CPU and monitored endpoints are healthy.")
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
                m1.markdown(f"**Action Executed**\n`{action}`")
                m2.markdown(f"**Confidence**\n`{confidence}%`")
                m3.markdown(f"**Source**\n`{source}`")

                st.markdown(f"**Root Cause:** {root_cause}")
                st.markdown("**Post-Mortem:**")
                st.markdown(post_mortem)

                post_mortem_md = f"""# SRE Incident Post-Mortem Report
- **Timestamp (UTC):** {ts}
- **Service:** {svc} (`{inc.get('target_url', '')}`)
- **Fault:** {err}
- **MTTR:** {mttr}s ({mode})
- **Action:** `{action}`

## Root Cause
{root_cause}

## Post-Mortem
{post_mortem}
"""
                st.download_button(
                    label="📄 Download Post-Mortem (.md)",
                    data=post_mortem_md,
                    file_name=f"sentinel_postmortem_{inc.get('id', idx+1)}.md",
                    mime="text/markdown",
                    key=f"dl_{inc.get('id', idx)}",
                )


live_telemetry_section()

st.divider()

# --- MULTI-TARGET VULNERABILITY SCANNER (HTTPS / CSV / PDF) ---
st.subheader("🔐 Vulnerability & Security Scanner (HTTPS • CSV • PDF)")

scan_col_url, scan_col_file = st.columns(2)

with scan_col_url:
    with st.container(border=True):
        st.markdown("#### 🌐 HTTPS Endpoint Audit")
        audit_https_input = st.text_input(
            "Enter HTTPS URL",
            placeholder="https://example.com or https://expired.badssl.com",
            key="sec_https_input",
        )
        if st.button("🛡️ Scan HTTPS URL", use_container_width=True, type="primary"):
            if audit_https_input.strip():
                with st.spinner("Scanning TLS, OWASP headers, cookies & secrets..."):
                    st.session_state["last_sec_scan"] = security_scanner.scan_https_vulnerabilities(audit_https_input)
            else:
                st.warning("Enter an `https://` URL to scan.")

with scan_col_file:
    with st.container(border=True):
        st.markdown("#### 📄 CSV & PDF Document Audit")
        uploaded_doc = st.file_uploader(
            "Upload CSV or PDF File",
            type=["csv", "pdf"],
            key="sec_file_uploader",
        )
        if st.button("🔎 Scan Uploaded File", use_container_width=True, type="primary"):
            if uploaded_doc is not None:
                raw_bytes = uploaded_doc.getvalue()
                fname = uploaded_doc.name
                with st.spinner(f"Auditing {fname}..."):
                    if fname.lower().endswith(".csv"):
                        st.session_state["last_sec_scan"] = security_scanner.scan_csv_vulnerabilities(raw_bytes, fname)
                    else:
                        st.session_state["last_sec_scan"] = security_scanner.scan_pdf_vulnerabilities(raw_bytes, fname)
            else:
                st.warning("Upload a `.csv` or `.pdf` file first.")

if "last_sec_scan" in st.session_state:
    scan_res = st.session_state["last_sec_scan"]
    if not scan_res.get("ok"):
        st.error(f"🚫 {scan_res.get('error')}")
    else:
        rep = scan_res["report"]
        sev = rep.overall_severity.upper()
        sev_icon = "🔴" if sev in {"CRITICAL", "HIGH"} else ("🟡" if sev == "MEDIUM" else "🟢")

        with st.container(border=True):
            s_m1, s_m2, s_m3, s_m4 = st.columns(4)
            s_m1.metric("Target", scan_res["type"])
            s_m2.metric("Severity", f"{sev_icon} {sev}")
            s_m3.metric("Risk Score", f"{rep.risk_score} / 100")
            s_m4.metric("Findings", scan_res["findings_count"])

            st.caption(f"📡 {scan_res['telemetry']}")
            st.markdown(f"**Summary:** {rep.executive_summary}")
            st.markdown("**Findings:**")
            st.markdown(rep.findings_breakdown)
            st.markdown("**Remediation:**")
            st.markdown(rep.remediation_steps)

            if scan_res.get("extracted_urls"):
                with st.expander(f"🔗 Extracted PDF URLs ({len(scan_res['extracted_urls'])})"):
                    for u in scan_res["extracted_urls"]:
                        st.code(u)

            act_c1, act_c2 = st.columns(2)
            with act_c1:
                sec_md = f"""# Security Audit Report
- **Target:** `{scan_res['target']}` ({scan_res['type']})
- **Severity:** {sev} ({rep.risk_score}/100)
- **Telemetry:** {scan_res['telemetry']}

## Summary
{rep.executive_summary}

## Findings
{rep.findings_breakdown}

## Remediation
{rep.remediation_steps}
"""
                st.download_button(
                    label="📥 Download Security Report (.md)",
                    data=sec_md,
                    file_name="sentinel_security_audit.md",
                    mime="text/markdown",
                    use_container_width=True,
                )
            with act_c2:
                if scan_res["findings_count"] > 0:
                    if st.button("🗄️ Save to Audit Trail", use_container_width=True):
                        db.log_incident(
                            {
                                "service_name": f"Security Audit ({scan_res['type']})",
                                "target_url": str(scan_res["target"])[:200],
                                "error_summary": f"{sev} Exposure ({scan_res['findings_count']} findings, Risk {rep.risk_score}/100)",
                                "root_cause": rep.executive_summary,
                                "recommended_action": "APPLY_SECURITY_HARDENING",
                                "confidence": 96,
                                "cited_source": "enterprise_sre_security_audit.json",
                                "mttr_seconds": 1.2,
                                "healing_mode": "Security Audit",
                                "post_mortem": f"{rep.findings_breakdown}\n\n**Remediation:**\n{rep.remediation_steps}",
                            }
                        )
                        st.toast("Saved to Supabase!", icon="🗄️")
                        st.rerun()

st.divider()

# --- SRE & SECURITY TROUBLESHOOTING COPILOT ---
st.subheader("💬 SRE & Security Copilot")

head_col, clear_col = st.columns([4, 1])
with head_col:
    answer_level = st.radio(
        "Answer Depth:",
        options=["Basic", "Medium", "Advanced"],
        index=1,
        horizontal=True,
    )
with clear_col:
    st.write("")
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state["chat_messages"] = []
        st.rerun()

if "chat_messages" not in st.session_state:
    st.session_state["chat_messages"] = [
        {
            "role": "assistant",
            "content": "Ask any SRE, server, database, or security vulnerability question below.",
        }
    ]

chat_box = st.container(height=300)
with chat_box:
    for msg in st.session_state["chat_messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

typed_prompt = st.chat_input("Ask an SRE or security question...")

if typed_prompt:
    st.session_state["chat_messages"].append({"role": "user", "content": f"**[{answer_level}]** {typed_prompt}"})
    with chat_box:
        with st.chat_message("user"):
            st.markdown(f"**[{answer_level}]** {typed_prompt}")
        with st.chat_message("assistant"):
            with st.spinner("Analyzing..."):
                reply = ask_sentinel_copilot(typed_prompt, answer_level, db.get_incidents(limit=3))
                formatted_reply = f"**[{answer_level}]**\n\n{reply}"
                st.markdown(formatted_reply)
    st.session_state["chat_messages"].append({"role": "assistant", "content": formatted_reply})
    st.rerun()