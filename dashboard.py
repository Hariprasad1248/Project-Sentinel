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