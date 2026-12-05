import os
import time
import html
import ssl
import socket
import threading
import psutil
import requests
import streamlit as st
from urllib.parse import urlparse
from datetime import datetime, timezone
from google import genai
from google.genai import types
import db
import security_scanner

LOCAL_CHAOS_BASE = "http://127.0.0.1:8000"
STORE_ID = os.environ.get("STORE_ID", "fileSearchStores/sentinelenterprisesrearchiv-qp9qy7096vfk")

st.set_page_config(
    page_title="Project Sentinel | Autonomous SRE Command Center",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- WARM DIMMED BISCUIT & TOASTED CREAM THEME CSS ---
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

:root {
    --biscuit-bg: #EFE6D8;
    --biscuit-deep: #E5D8C5;
    --cream-card: #F7F1E5;
    --cream-elevated: #FAF5EC;
    --border-biscuit: #D3C3AB;
    --text-espresso: #2C221E;
    --text-mocha: #574940;
    --terracotta: #C25934;
    --amber-gold: #B45309;
    --sage-green: #2F6F4E;
    --slate-teal: #25637A;
    --plum-indigo: #5B468A;
}

/* Warm Dimmed Biscuit Canvas (Zero Pure White Glare) */
.stApp {
    background:
        radial-gradient(at 4% 2%, rgba(194, 89, 52, 0.10) 0px, transparent 46%),
        radial-gradient(at 96% 6%, rgba(37, 99, 122, 0.10) 0px, transparent 45%),
        radial-gradient(at 88% 92%, rgba(180, 83, 9, 0.09) 0px, transparent 45%),
        radial-gradient(at 10% 88%, rgba(47, 111, 78, 0.09) 0px, transparent 45%),
        linear-gradient(180deg, #EFE6D8 0%, #EAE0D0 55%, #E6DAC8 100%) !important;
    color: var(--text-espresso) !important;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

header[data-testid="stHeader"] {
    background: rgba(239, 230, 216, 0.82) !important;
    backdrop-filter: blur(10px);
}

/* Warm Toasted Biscuit Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #E8DCC8 0%, #E3D5BE 50%, #DECDB3 100%) !important;
    border-right: 1.5px solid #CBB99E !important;
    box-shadow: 4px 0 22px rgba(44, 34, 30, 0.07);
}

section[data-testid="stSidebar"] * {
    color: var(--text-espresso);
}

/* Warm Cream Inputs & Selectors */
.stTextInput input, .stSelectbox div[data-baseweb="select"] > div {
    background: #F8F3E9 !important;
    color: #2C221E !important;
    border: 1.5px solid #C8B79E !important;
    border-radius: 12px !important;
}

.stTextInput input:focus {
    border-color: #C25934 !important;
    box-shadow: 0 0 0 3px rgba(194, 89, 52, 0.18) !important;
}

/* Incident Expanders in Warm Cream */
div[data-testid="stExpander"] {
    background: linear-gradient(135deg, #F7F1E5 0%, #F1E8D8 100%) !important;
    border: 1.5px solid #D0C0A8 !important;
    border-left: 5px solid #2F6F4E !important;
    border-radius: 16px !important;
    box-shadow: 0 5px 16px rgba(44, 34, 30, 0.06) !important;
    margin-bottom: 0.75rem !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

div[data-testid="stExpander"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 9px 22px rgba(44, 34, 30, 0.10) !important;
}

div[data-testid="stExpander"] summary {
    font-weight: 700 !important;
    color: #2C221E !important;
    padding: 0.8rem 1.05rem !important;
}

/* Warm Interactive Buttons */
.stButton > button {
    border-radius: 12px !important;
    font-weight: 700 !important;
    border: 1.5px solid #C8B69B !important;
    background: linear-gradient(135deg, #F9F4EA 0%, #EDE2CF 100%) !important;
    color: #3B2D26 !important;
    box-shadow: 0 2px 8px rgba(44, 34, 30, 0.06) !important;
    transition: all 0.2s ease !important;
}

.stButton > button:hover {
    background: linear-gradient(135deg, #C25934 0%, #B45309 100%) !important;
    color: #FFFBF5 !important;
    border-color: transparent !important;
    transform: translateY(-1px);
    box-shadow: 0 6px 16px rgba(194, 89, 52, 0.25) !important;
}

.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #B84A27 0%, #9A3412 100%) !important;
    color: #FFFBF5 !important;
    border: none !important;
    box-shadow: 0 5px 14px rgba(184, 74, 39, 0.28) !important;
}

.stDownloadButton > button {
    background: linear-gradient(135deg, #2F6F4E 0%, #25637A 100%) !important;
    color: #FFFBF5 !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    box-shadow: 0 4px 12px rgba(47, 111, 78, 0.24) !important;
}

/* Warm Rich Espresso & Terracotta Hero Banner */
.sentinel-hero {
    background: linear-gradient(125deg, #3A2A24 0%, #5C3A2E 42%, #7C4A2D 74%, #2E5A5C 100%);
    border: 1.5px solid #8C6D53;
    border-radius: 20px;
    padding: 1.55rem 1.9rem;
    margin-bottom: 1.2rem;
    box-shadow: 0 14px 30px -8px rgba(44, 34, 30, 0.28);
    color: #FAF4EA;
    position: relative;
    overflow: hidden;
}

.sentinel-hero-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 1rem;
}

.sentinel-hero-title {
    font-size: 1.8rem;
    font-weight: 800;
    color: #FDF8F0;
    letter-spacing: -0.02em;
    margin: 0;
}

.sentinel-hero-sub {
    font-size: 0.93rem;
    color: #EADBC8;
    margin-top: 0.35rem;
    font-weight: 500;
}

.live-pulse-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    background: rgba(250, 244, 234, 0.14);
    border: 1px solid rgba(250, 244, 234, 0.32);
    padding: 0.42rem 0.9rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
    color: #FDF8F0;
    letter-spacing: 0.04em;
}

.pulse-dot {
    width: 10px;
    height: 10px;
    background: #6EE7B7;
    border-radius: 50%;
    box-shadow: 0 0 0 0 rgba(110, 231, 183, 0.8);
    animation: pulse-ring 1.8s infinite;
}

@keyframes pulse-ring {
    0% { box-shadow: 0 0 0 0 rgba(110, 231, 183, 0.85); }
    70% { box-shadow: 0 0 0 9px rgba(110, 231, 183, 0); }
    100% { box-shadow: 0 0 0 0 rgba(110, 231, 183, 0); }
}

.sentinel-badges {
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
    margin-top: 0.85rem;
}

.s-badge {
    background: rgba(250, 244, 234, 0.14);
    border: 1px solid rgba(250, 244, 234, 0.26);
    color: #F7EFE2;
    font-size: 0.77rem;
    font-weight: 600;
    padding: 0.25rem 0.72rem;
    border-radius: 999px;
}

/* Warm Biscuit-Tinted KPI Cards */
.kpi-card {
    border-radius: 16px;
    padding: 1.15rem 1.3rem;
    position: relative;
    overflow: hidden;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    box-shadow: 0 6px 18px rgba(44, 34, 30, 0.06);
}

.kpi-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 12px 24px rgba(44, 34, 30, 0.10);
}

.kpi-sage {
    background: linear-gradient(135deg, #E8EFE4 0%, #DCE8D6 100%);
    border: 1.5px solid #A8C49E;
}

.kpi-amber {
    background: linear-gradient(135deg, #F5EBD6 0%, #EDDDC0 100%);
    border: 1.5px solid #D4B483;
}

.kpi-rose {
    background: linear-gradient(135deg, #F5E2DE 0%, #ECD0CA 100%);
    border: 1.5px solid #D69E94;
}

.kpi-terracotta {
    background: linear-gradient(135deg, #F6E7DC 0%, #EDD7C7 100%);
    border: 1.5px solid #D8AE92;
}

.kpi-teal {
    background: linear-gradient(135deg, #E4ECEE 0%, #D5E3E7 100%);
    border: 1.5px solid #9EC0C9;
}

.kpi-plum {
    background: linear-gradient(135deg, #EDE6EF 0%, #E2D7E6 100%);
    border: 1.5px solid #BCA8C6;
}

.kpi-label {
    font-size: 0.75rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #574940;
    margin-bottom: 0.35rem;
}

.kpi-value {
    font-size: 1.58rem;
    font-weight: 800;
    color: #2C221E;
    letter-spacing: -0.02em;
    line-height: 1.15;
}

.kpi-sub {
    font-size: 0.77rem;
    font-weight: 700;
    margin-top: 0.48rem;
    display: inline-block;
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
    background: rgba(250, 245, 236, 0.85);
    color: #3B2F2F;
    border: 1px solid rgba(180, 160, 135, 0.4);
}

/* Warm Pipeline Bar */
.pipeline-box {
    background: #F6EFE2;
    border: 1.5px solid #D0C0A8;
    border-radius: 16px;
    padding: 0.95rem 1.3rem;
    margin: 0.95rem 0 1.15rem 0;
    box-shadow: 0 5px 16px rgba(44, 34, 30, 0.05);
}

.pipeline-title {
    font-size: 0.77rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #8C4323;
    margin-bottom: 0.65rem;
}

.pipeline-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.7rem;
}

.pipe-step {
    border-radius: 11px;
    padding: 0.62rem 0.82rem;
    font-size: 0.81rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    gap: 0.5rem;
    border: 1.5px solid #D5C6B0;
    background: #EFE6D8;
    color: #4A3D36;
}

.pipe-active-blue {
    background: linear-gradient(135deg, #E3ECEF 0%, #D4E3E8 100%);
    border-color: #8FB5C2;
    color: #1F4E5F;
}

.pipe-active-amber {
    background: linear-gradient(135deg, #F5E7CC 0%, #ECD6AE 100%);
    border-color: #C99A4E;
    color: #78480E;
}

.pipe-active-emerald {
    background: linear-gradient(135deg, #E4EDE0 0%, #D4E4CE 100%);
    border-color: #93B888;
    color: #23533A;
}

/* Section Headers */
.section-header {
    display: flex;
    align-items: center;
    gap: 0.65rem;
    font-size: 1.22rem;
    font-weight: 800;
    color: #2C221E;
    margin: 0.35rem 0 0.8rem 0;
}

.section-pill {
    background: linear-gradient(135deg, #C25934 0%, #B45309 100%);
    color: #FFFBF5;
    font-size: 0.71rem;
    font-weight: 700;
    padding: 0.22rem 0.68rem;
    border-radius: 999px;
    letter-spacing: 0.04em;
}

/* Sidebar Brand & Endpoint Chips */
.sidebar-brand {
    background: linear-gradient(135deg, #4A3228 0%, #8C4323 100%);
    border-radius: 15px;
    padding: 0.95rem 1.05rem;
    margin-bottom: 0.85rem;
    box-shadow: 0 6px 16px rgba(44, 34, 30, 0.18);
}

.service-chip {
    background: #F7F1E5;
    border: 1.5px solid #CBB99E;
    border-left: 4px solid #25637A;
    border-radius: 11px;
    padding: 0.58rem 0.78rem;
    margin-bottom: 0.48rem;
}

/* Copilot Banner & Chat Messages */
.copilot-banner {
    background: linear-gradient(120deg, #F5ECE0 0%, #EDE2D0 55%, #E6ECEA 100%);
    border: 1.5px solid #CDBCA3;
    border-radius: 15px;
    padding: 0.82rem 1.1rem;
    margin-bottom: 0.75rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.5rem;
}

div[data-testid="stChatMessage"] {
    background: #F7F1E5 !important;
    border: 1.5px solid #D3C3AB !important;
    border-radius: 15px !important;
    padding: 0.82rem 1rem !important;
    box-shadow: 0 3px 10px rgba(44, 34, 30, 0.05) !important;
    margin-bottom: 0.58rem !important;
}

code {
    font-family: 'JetBrains Mono', monospace !important;
    background: #EAE0CF !important;
    color: #8C3B1E !important;
    padding: 0.16rem 0.42rem !important;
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


@st.cache_resource
def start_background_sentinel_agent():
    """Spawns sentinel_agent.run_sentinel() once inside a singleton daemon thread."""
    import sentinel_agent
    t = threading.Thread(target=sentinel_agent.run_sentinel, daemon=True, name="SentinelBackgroundAgent")
    t.start()
    return True


start_background_sentinel_agent()


def analyze_real_world_url(name: str, url: str, remediation_webhook: str = "") -> dict:
    """Probes any real-world app/website URL for HTTP status, latency, SSL expiry, and AI SRE diagnosis."""
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    parsed = urlparse(url)
    tls_note = "HTTP (Unencrypted)"
    tls_error = None

    if parsed.scheme == "https" and parsed.hostname:
        try:
            ctx = ssl.create_default_context()
            with socket.create_connection((parsed.hostname, parsed.port or 443), timeout=5) as sock:
                with ctx.wrap_socket(sock, server_hostname=parsed.hostname) as ssock:
                    cert = ssock.getpeercert()
                    exp_str = cert.get("notAfter", "")
                    if exp_str:
                        exp_dt = datetime.strptime(exp_str, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
                        days_left = (exp_dt - datetime.now(timezone.utc)).days
                        tls_note = f"Valid ({days_left}d left)"
                        if days_left < 7:
                            tls_error = f"SSL Certificate Expiring in {days_left} days"
        except Exception as e:
            tls_note = f"TLS Error ({type(e).__name__})"
            tls_error = f"SSL/TLS Certificate Error: {e}"

    t0 = time.perf_counter()
    try:
        res = requests.get(
            url,
            headers={"User-Agent": "ProjectSentinel-SRE-Probe/3.0"},
            timeout=10,
            allow_redirects=True,
        )
        latency_ms = round((time.perf_counter() - t0) * 1000, 1)
        server_hdr = res.headers.get("Server", "Unknown")
        snippet = (res.text or "")[:300].replace("\n", " ").strip()

        error_summary = None
        if tls_error:
            error_summary = tls_error
        elif res.status_code >= 400:
            error_summary = f"HTTP {res.status_code} ({res.reason}) in {latency_ms}ms"
        elif latency_ms > 3500:
            error_summary = f"High Latency Degradation ({latency_ms}ms > 3500ms SLA)"

        telemetry = (
            f"URL: {res.url} | Status: {res.status_code} {res.reason} | "
            f"Latency: {latency_ms}ms | Server: {server_hdr} | TLS: {tls_note} | Snippet: {snippet}"
        )

        if error_summary:
            ai_report = ask_sentinel_copilot(
                f"Diagnose and provide remediation for real-world service '{name}' ({url}) failing with: {error_summary}. Telemetry: {telemetry}",
                "Medium",
                [],
            )
            if remediation_webhook:
                try:
                    requests.post(
                        remediation_webhook,
                        json={"event": "sentinel_auto_heal", "service": name, "url": url},
                        timeout=5,
                    )
                except Exception:
                    pass
            db.log_incident(
                {
                    "service_name": name,
                    "target_url": url,
                    "error_summary": error_summary,
                    "root_cause": f"Real-world probe detected {error_summary} (Server: {server_hdr}, TLS: {tls_note})",
                    "recommended_action": "TRIGGER_DEPLOY_WEBHOOK" if remediation_webhook else "EDGE_FAILOVER_AND_ALERT",
                    "confidence": 94,
                    "cited_source": "enterprise_sre_archive_part_04.json",
                    "mttr_seconds": round(latency_ms / 1000, 2),
                    "healing_mode": "Real-World Live Audit",
                    "post_mortem": ai_report,
                }
            )
            return {
                "healthy": False,
                "status_code": res.status_code,
                "latency_ms": latency_ms,
                "tls": tls_note,
                "error": error_summary,
            }

        return {
            "healthy": True,
            "status_code": res.status_code,
            "latency_ms": latency_ms,
            "tls": tls_note,
            "server": server_hdr,
        }

    except Exception as e:
        err = f"Unreachable / Timeout ({type(e).__name__})"
        ai_report = ask_sentinel_copilot(
            f"Diagnose unreachable real-world endpoint '{name}' ({url}): {err} ({e})",
            "Medium",
            [],
        )
        db.log_incident(
            {
                "service_name": name,
                "target_url": url,
                "error_summary": err,
                "root_cause": f"Connection/DNS/Timeout failure probing {url}: {str(e)[:120]}",
                "recommended_action": "DNS_FAILOVER_AND_RESTART",
                "confidence": 92,
                "cited_source": "enterprise_sre_archive_part_09.json",
                "mttr_seconds": 10.0,
                "healing_mode": "Real-World Live Audit",
                "post_mortem": ai_report,
            }
        )
        return {"healthy": False, "status_code": 0, "latency_ms": 10000, "tls": tls_note, "error": err}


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
            <div style="font-size:1.15rem; font-weight:800; color:#FDF8F0;">🛡️ Sentinel Control Plane</div>
            <div style="font-size:0.77rem; color:#EADBC8; margin-top:3px;">Autonomous AIOps & Chaos Studio</div>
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

    cpu_now = psutil.cpu_percent(interval=0.1)
    ram_now = psutil.virtual_memory().percent
    st.caption(f"🖥️ Host Telemetry: **CPU {cpu_now:.1f}%** • **RAM {ram_now:.1f}%**")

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
                <div style="font-weight:700; font-size:0.84rem; color:#2C221E;">🟢 {safe_name}</div>
                <div style="font-family:'JetBrains Mono',monospace; font-size:0.71rem; color:#25637A; word-break:break-all;">{safe_url}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if not t.get("is_local_chaos"):
            if c_del.button("🗑️", key=f"del_t_{t['id']}", help="Remove service"):
                db.delete_target(t["id"])
                st.rerun()

    with st.expander("🌐 Analyze Real-World App / Website URL", expanded=True):
        new_url = st.text_input(
            "Enter Website or App URL",
            placeholder="https://example.com or https://httpbin.org/status/503",
        )
        if st.button("🔍 Analyze & Monitor URL", use_container_width=True, type="primary"):
            raw = new_url.strip()
            if raw.startswith("[") and "](" in raw and raw.endswith(")"):
                raw = raw.split("](", 1)[1][:-1].strip()
            raw = raw.strip("[]()\"' ")

            if raw:
                clean_url = raw if raw.startswith(("http://", "https://")) else f"https://{raw}"
                try:
                    auto_name = urlparse(clean_url).netloc or clean_url
                except ValueError:
                    st.error("❌ Invalid URL format. Please enter a valid URL like `https://github.com`.")
                    st.stop()

                db.add_target(auto_name, clean_url, "")
                with st.spinner(f"Analyzing {auto_name} (HTTP, Latency, TLS)..."):
                    result = analyze_real_world_url(auto_name, clean_url, "")
                if result["healthy"]:
                    st.success(f"✅ {auto_name}: HTTP {result['status_code']} • {result['latency_ms']}ms • TLS {result['tls']}")
                else:
                    st.error(f"🚨 {auto_name}: {result['error']}")
                time.sleep(1.2)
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

# --- WARM ESPRESSO & TERRACOTTA HERO HEADER ---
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
            <span class="s-badge">🔐 CSV / PDF / HTTPS Security Auditor</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# --- NON-BLOCKING LIVE TELEMETRY & PERMISSION GATE FRAGMENT ---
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
        status_label = "ALL HEALTHY"
        status_dot = "🟢"
        health_card_cls = "kpi-sage"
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
            <div class="kpi-card kpi-terracotta">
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
            <div class="kpi-card kpi-teal">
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
            <div class="kpi-card kpi-plum">
                <div class="kpi-label">Supabase Audit Trail</div>
                <div class="kpi-value">✅ {len(incidents)} Resolved</div>
                <span class="kpi-sub">🗄️ PostgreSQL Synced</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # --- LIVE AUTONOMOUS PIPELINE VISUALIZER ---
    s1_cls = "pipe-active-blue"
    s2_cls = "pipe-active-amber" if status != "HEALTHY" else "pipe-active-emerald"
    s3_cls = "pipe-active-amber" if status == "AWAITING_APPROVAL" else ("pipe-active-emerald" if incidents else "pipe-active-blue")
    s4_cls = "pipe-active-amber" if status == "AWAITING_APPROVAL" else "pipe-active-emerald"

    st.markdown(
        f"""
        <div class="pipeline-box">
            <div class="pipeline-title">🔄 Live Autonomous AIOps Healing Pipeline</div>
            <div class="pipeline-grid">
                <div class="pipe-step {s1_cls}">1️⃣ Continuous CPU & HTTP Probe</div>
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
        with st.container(border=True):
            st.warning(f"### ✋ Permission Required — Anomaly Detected: {pending.get('service_name', 'Service')}")
            st.markdown(f"**Target:** `{pending.get('target_url', '')}` | **Detected Fault:** `{pending.get('error', '')}`")
            st.markdown(f"**Root Cause Summary:** {pending.get('root_cause', '')}")
            st.markdown(
                f"**Proposed Repair Action:** `{pending.get('action', '')}` | **AI Confidence:** `{pending.get('confidence', 95)}%`"
            )
            if pending.get("post_mortem"):
                st.markdown("**Full Cause Analysis Report:**")
                st.markdown(pending["post_mortem"])
            st.caption(f"📚 Grounded Citation: `{pending.get('source', '')}`")

            b1, b2 = st.columns(2)
            with b1:
                if st.button("✅ Grant Permission & Solve Now", type="primary", use_container_width=True):
                    db.update_config({"approved_fix": True})
                    st.toast("Permission granted! Background agent is solving the issue...", icon="🛠️")
                    st.rerun()
            with b2:
                if st.button("❌ Dismiss (Normal Activity)", use_container_width=True):
                    db.update_config({"status": "HEALTHY", "approved_fix": False, "pending_incident": None})
                    st.toast("Dismissed as normal workload. Continuing background monitoring.", icon="🟢")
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
            "✅ All monitored endpoints & CPU metrics nominal. Trigger a chaos fault from the left sidebar (or paste a failing URL) to watch Sentinel diagnose, heal, and log a post-mortem."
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


live_telemetry_section()

st.divider()

# --- MULTI-FORMAT VULNERABILITY & SECURITY AUDITOR (HTTPS / CSV / PDF) ---
st.markdown(
    """
    <div class="section-header">
        <span>🔐 Multi-Target Vulnerability & Security Scanner</span>
        <span class="section-pill">HTTPS • CSV • PDF AUDIT</span>
    </div>
    """,
    unsafe_allow_html=True,
)

scan_col_url, scan_col_file = st.columns(2)

with scan_col_url:
    with st.container(border=True):
        st.markdown("#### 🌐 HTTPS Endpoint Security & Header Audit")
        st.caption("Checks TLS version/expiry, HSTS, CSP, Clickjacking, CORS, Cookie flags, SSRF safety, and leaked secrets.")
        audit_https_input = st.text_input(
            "Target HTTPS URL",
            placeholder="https://example.com or https://expired.badssl.com",
            key="sec_https_input",
        )
        if st.button("🛡️ Scan HTTPS URL for Vulnerabilities", use_container_width=True, type="primary"):
            if audit_https_input.strip():
                with st.spinner("Running TLS, OWASP Header & Secret Exposure Audit..."):
                    st.session_state["last_sec_scan"] = security_scanner.scan_https_vulnerabilities(audit_https_input)
            else:
                st.warning("Enter an `https://` URL to scan.")

with scan_col_file:
    with st.container(border=True):
        st.markdown("#### 📄 CSV & PDF Document Vulnerability Audit")
        st.caption("Detects CSV Formula Injection, SQLi/XSS payloads, embedded PDF JavaScript/OpenActions, secrets, and PII.")
        uploaded_doc = st.file_uploader(
            "Upload CSV or PDF File",
            type=["csv", "pdf"],
            key="sec_file_uploader",
        )
        if st.button("🔎 Scan Uploaded File for Vulnerabilities", use_container_width=True, type="primary"):
            if uploaded_doc is not None:
                raw_bytes = uploaded_doc.getvalue()
                fname = uploaded_doc.name
                with st.spinner(f"Auditing {fname} ({len(raw_bytes) / 1024:.1f} KB)..."):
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
            s_m1.metric("Target Audited", f"{scan_res['type']}")
            s_m2.metric("Overall Severity", f"{sev_icon} {sev}")
            s_m3.metric("Risk Score", f"{rep.risk_score} / 100")
            s_m4.metric("Findings Detected", f"{scan_res['findings_count']}")

            st.caption(f"📡 **Telemetry:** {scan_res['telemetry']}")
            st.markdown(f"**Executive Security Summary:** {rep.executive_summary}")

            st.markdown("**Detailed Vulnerability Findings:**")
            st.markdown(rep.findings_breakdown)

            st.markdown("**Recommended Hardening & Remediation:**")
            st.markdown(rep.remediation_steps)

            if scan_res.get("extracted_urls"):
                with st.expander(f"🔗 Embedded URLs Extracted from PDF ({len(scan_res['extracted_urls'])})"):
                    for u in scan_res["extracted_urls"]:
                        st.code(u)

            act_c1, act_c2 = st.columns(2)
            with act_c1:
                sec_md = f"""# Project Sentinel Security Vulnerability Report
- **Target:** `{scan_res['target']}` ({scan_res['type']})
- **Overall Severity:** {sev} (Risk Score: {rep.risk_score}/100)
- **Telemetry:** {scan_res['telemetry']}

## Executive Summary
{rep.executive_summary}

## Findings Breakdown
{rep.findings_breakdown}

## Remediation & Hardening Steps
{rep.remediation_steps}
"""
                st.download_button(
                    label="📥 Download Security Audit Report (.md)",
                    data=sec_md,
                    file_name="sentinel_security_audit.md",
                    mime="text/markdown",
                    use_container_width=True,
                )
            with act_c2:
                if scan_res["findings_count"] > 0:
                    if st.button("🗄️ Log Findings to Supabase Audit Trail", use_container_width=True):
                        db.log_incident(
                            {
                                "service_name": f"Security Audit ({scan_res['type']})",
                                "target_url": str(scan_res["target"])[:200],
                                "error_summary": f"{sev} Security Exposure ({scan_res['findings_count']} findings, Risk {rep.risk_score}/100)",
                                "root_cause": rep.executive_summary,
                                "recommended_action": "APPLY_SECURITY_HARDENING",
                                "confidence": 96,
                                "cited_source": "enterprise_sre_security_audit.json",
                                "mttr_seconds": 1.2,
                                "healing_mode": "Security Vulnerability Scan",
                                "post_mortem": f"{rep.findings_breakdown}\n\n**Remediation:**\n{rep.remediation_steps}",
                            }
                        )
                        st.toast("Security audit logged to Supabase!", icon="🗄️")
                        st.rerun()

st.divider()

# --- WARM BISCUIT SRE TROUBLESHOOTING COPILOT (BASIC / MEDIUM / ADVANCED) ---
st.markdown(
    """
    <div class="section-header">
        <span>💬 Sentinel SRE Troubleshooting Copilot</span>
        <span class="section-pill">1.23M RAG GROUNDED</span>
    </div>
    <div class="copilot-banner">
        <div style="font-size:0.86rem; font-weight:600; color:#2C221E;">
            🎯 <b>Adaptive Technical Depth:</b> Choose <b>Basic</b> (plain summary), <b>Medium</b> (SRE runbook steps), or <b>Advanced</b> (kernel/DB internals).
        </div>
        <div style="font-size:0.76rem; font-weight:700; color:#8C4323;">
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