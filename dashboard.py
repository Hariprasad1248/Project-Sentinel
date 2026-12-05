import os
import sys
import time
import requests
import streamlit as st
from google import genai
from google.genai import types
import db

LOCAL_CHAOS_BASE = "http://127.0.0.1:8000"
STORE_ID = os.environ.get("STORE_ID", "fileSearchStores/sentinelenterprisesrearchiv-qp9qy7096vfk")

st.set_page_config(page_title="Project Sentinel | Real-World AIOps", page_icon="🛡️", layout="wide")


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
    st.title("🛡️ Sentinel Controls")
    st.caption("Supabase-Backed Production AIOps")
    st.divider()

    st.subheader("⚙️ Remediation Governance")
    auto_heal = st.toggle("Autonomous Self-Healing", value=bool(cfg.get("auto_heal", True)))
    if auto_heal != bool(cfg.get("auto_heal", True)):
        db.update_config({"auto_heal": auto_heal})
        st.rerun()

    if auto_heal:
        st.success("Mode: **Fully Autonomous** (Zero-touch recovery)")
    else:
        st.warning("Mode: **Human-in-the-Loop** (Pauses for approval)")

    with st.expander("🔔 On-Call Alert Webhook (Slack/Discord)"):
        hook_input = st.text_input(
            "Webhook URL",
            value=cfg.get("webhook_url") or "",
            placeholder="https://discord.com/api/webhooks/...",
        )
        if st.button("Save Alert Webhook", use_container_width=True):
            db.update_config({"webhook_url": hook_input.strip()})
            st.toast("Alert webhook saved to Supabase!", icon="🔔")

    st.divider()

    st.subheader("🌐 Monitored Services")
    for t in targets:
        c_name, c_del = st.columns([4, 1])
        c_name.markdown(f"**{t['name']}**\n`{t['url']}`")
        if not t.get("is_local_chaos"):
            if c_del.button("🗑️", key=f"del_t_{t['id']}", help="Remove service"):
                db.delete_target(t["id"])
                st.rerun()

    with st.expander("➕ Add Real-World URL / API"):
        new_name = st.text_input("Service Name", placeholder="e.g., Auth API / Production Site")
        new_url = st.text_input("Health Endpoint URL", placeholder="https://httpbin.org/status/503")
        new_hook = st.text_input("Remediation Webhook (Optional)", placeholder="https://api.render.com/deploy/srv-...")
        if st.button("Register Service in Supabase", use_container_width=True):
            if new_name and new_url:
                db.add_target(new_name, new_url, new_hook)
                st.toast(f"Added {new_name}!", icon="🌐")
                st.rerun()

    st.divider()

    st.subheader("💥 Chaos Engineering Simulator")
    st.caption("Inject faults into local Payment Microservice:")

    if st.button("💾 Inject Memory Leak (500 OOM)", use_container_width=True):
        try:
            requests.post(f"{LOCAL_CHAOS_BASE}/chaos/memory_leak", timeout=3)
            st.toast("Memory leak injected!", icon="💾")
        except Exception as e:
            st.error(f"Local target unreachable: {e}")

    if st.button("🗄️ Exhaust DB Conn Pool (503)", use_container_width=True):
        try:
            requests.post(f"{LOCAL_CHAOS_BASE}/chaos/db_pool", timeout=3)
            st.toast("DB connection pool exhausted!", icon="🗄️")
        except Exception as e:
            st.error(f"Local target unreachable: {e}")

    if st.button("🌐 Upstream Rate-Limit Storm (429)", use_container_width=True):
        try:
            requests.post(f"{LOCAL_CHAOS_BASE}/chaos/rate_limit", timeout=3)
            st.toast("429 API storm triggered!", icon="🌐")
        except Exception as e:
            st.error(f"Local target unreachable: {e}")

    if st.button("🔐 SSL Certificate Drift (502)", use_container_width=True):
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

# --- MAIN HEADER ---
st.title("🛡️ Project Sentinel — Autonomous SRE Command Center")
st.caption("Google Gemini 3.5 Flash-Lite • 1 GB SRE File Search RAG (1.23M+ Records) • Supabase PostgreSQL Persistence")


# --- LIVE TELEMETRY SECTION ---
def live_telemetry_section():
    live_cfg = db.get_config()
    live_targets = db.get_targets()
    incidents = db.get_incidents(limit=30)

    avg_mttr = round(sum(float(i.get("mttr_seconds", 3.0)) for i in incidents) / len(incidents), 2) if incidents else 0.0
    status = live_cfg.get("status", "HEALTHY")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        status_display = (
            "🟢 ALL HEALTHY"
            if status == "HEALTHY"
            else ("🟡 AWAITING APPROVAL" if status == "AWAITING_APPROVAL" else "🔴 INCIDENT")
        )
        st.metric("Fleet Health", status_display, f"{len(live_targets)} Active Endpoints")
    with col2:
        st.metric("Mean Time to Recovery", f"{avg_mttr}s" if incidents else "Ready")
    with col3:
        st.metric("Gemini RAG Store", "1.23M Records", "25 Cloud Archives")
    with col4:
        st.metric("Supabase Audit Log", f"{len(incidents)} Resolved", "PostgreSQL Synced")

    st.divider()

    if status == "AWAITING_APPROVAL" and live_cfg.get("pending_incident"):
        pending = live_cfg["pending_incident"]
        st.warning(f"### ✋ Human Approval Required — {pending.get('service_name', 'Service')}")
        c1, c2 = st.columns([3, 1])
        with c1:
            st.markdown(f"**Target:** `{pending.get('target_url', '')}` | **Fault:** `{pending.get('error', '')}`")
            st.markdown(f"**AI Root Cause:** {pending.get('root_cause', '')}")
            st.markdown(f"**Proposed Action:** `{pending.get('action', '')}` | **Confidence:** `{pending.get('confidence', 95)}%`")
            st.caption(f"📚 Grounded Citation: `{pending.get('source', '')}`")
        with c2:
            st.write("")
            if st.button("✅ Approve & Execute Fix", type="primary", use_container_width=True):
                db.update_config({"approved_fix": True})
                st.rerun()
        st.divider()

    st.subheader("📋 Supabase Incident Audit Trail & AI Post-Mortems")
    if not incidents:
        st.info(
            "✅ All monitored endpoints nominal. Inject a chaos fault from the sidebar to watch Sentinel diagnose, heal, and persist to Supabase."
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
                f"✅ [{ts}] {svc} — {err}  →  Healed in {mttr}s ({mode})",
                expanded=(idx == 0),
            ):
                m1, m2, m3 = st.columns(3)
                m1.markdown(f"**Remediation Executed:**\n`{action}`")
                m2.markdown(f"**AI Confidence:**\n`{confidence}%`")
                m3.markdown(f"**RAG Grounding Citation:**\n`{source}`")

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


# Use @st.fragment on Linux/Render (instant cloud render) and standard rerun on Windows (avoids Smart App Control DLL block)
_use_fragment = not sys.platform.startswith("win")
if _use_fragment:
    live_telemetry_section = st.fragment(run_every="3s")(live_telemetry_section)

live_telemetry_section()

st.divider()

# --- MINI SRE TROUBLESHOOTING CHATBOT (BASIC / MEDIUM / ADVANCED) ---
st.subheader("💬 Sentinel SRE Troubleshooting Copilot")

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
            "content": "Ask me any infrastructure, database, or outage troubleshooting question. Pick **Basic**, **Medium**, or **Advanced** above to control answer depth.",
        }
    ]

chat_box = st.container(height=320)
with chat_box:
    for msg in st.session_state["chat_messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

if user_prompt := st.chat_input("Ask about an incident or error (e.g., How do I fix HTTP 503 DB pool exhaustion?)"):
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