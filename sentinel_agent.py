import os
import json
import time
import requests
import psutil
import subprocess
import sys
from datetime import datetime
from google import genai
from google.genai import types
from pydantic import BaseModel

# Initialize Gemini client (Set GEMINI_API_KEY in your environment)
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

TARGET_URL = "http://127.0.0.1:8000"
STATE_FILE = "sentinel_state.json"
STORE_ID = os.environ.get("STORE_ID", "fileSearchStores/sentinelenterprisesrearchiv-qp9qy7096vfk")

# Structured output schema for reliable AI decisions
class IncidentDiagnosis(BaseModel):
    root_cause: str
    affected_component: str
    recommended_action: str  # e.g., "restart_service" or "rollback_deployment"
    risk_level: str          # "LOW" or "HIGH"
    confidence: str

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            return json.load(f)
    return {"status": "HEALTHY", "metrics": [], "incidents": [], "pending_approval": None}

def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)

def get_recent_logs(lines=15):
    if not os.path.exists("target_app.log"):
        return "No logs available."
    with open("target_app.log", "r") as f:
        return "".join(f.readlines()[-lines:])

def analyze_with_gemini(logs, cpu, ram):
    prompt = f"""
    You are Project Sentinel, an autonomous Site Reliability Engineer (SRE).
    An anomaly was detected on 'payment-api'.
    Current System Metrics -> CPU: {cpu}%, RAM: {ram}%
    Recent Logs:
    {logs}

    Identify the root cause and choose a remediation action:
    - Use 'restart_service' (risk_level: 'LOW') for memory leaks or hung workers.
    - Use 'rollback_deployment' (risk_level: 'HIGH') for bad code releases.
    """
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
            response_mime_type="application/json",
            response_schema=IncidentDiagnosis,
            temperature=0.1,
        ),
    )

    # Print which cloud archive file(s) Gemini retrieved for live verification
    if response.candidates and response.candidates[0].grounding_metadata:
        chunks = response.candidates[0].grounding_metadata.grounding_chunks or []
        sources = {c.retrieved_context.title for c in chunks if getattr(c, "retrieved_context", None)}
        if sources:
            print(f"📚 Grounded in Cloud Archive: {sources}")

    return json.loads(response.text)

def execute_recovery():
    try:
        requests.post(f"{TARGET_URL}/recover", timeout=3)
        print("✅ Service recovered via /recover API endpoint!")
    except requests.exceptions.RequestException:
        print("🔄 Target app process is offline. Restarting target_app.py automatically...")
        subprocess.Popen([sys.executable, "-m", "uvicorn", "target_app:app", "--host", "127.0.0.1", "--port", "8000"])
        for _ in range(15):
            time.sleep(1)
            try:
                if requests.get(f"{TARGET_URL}/health", timeout=2).status_code == 200:
                    print("✅ target_app.py restarted and back online!")
                    return
            except requests.exceptions.RequestException:
                pass

def run_sentinel_loop():
    print("🛡️ Project Sentinel Agent started in background...")
    while True:
        state = load_state()
        cpu = psutil.cpu_percent(interval=1)
        ram = psutil.virtual_memory().percent
        timestamp = datetime.now().strftime("%H:%M:%S")

        # Check target health
        try:
            res = requests.get(f"{TARGET_URL}/health", timeout=2)
            healthy = res.status_code == 200
        except Exception:
            healthy = False

        # Record live metrics
        state["metrics"].append({"time": timestamp, "cpu": cpu, "ram": ram, "healthy": int(healthy)})
        state["metrics"] = state["metrics"][-30:]  # Keep last 30 points

        if healthy:
            state["status"] = "HEALTHY"
        else:
            state["status"] = "CRITICAL"
            print("⚠️ Anomaly detected! Running Gemini Root Cause Analysis...")
            logs = get_recent_logs()
            diagnosis = analyze_with_gemini(logs, cpu, ram)

            incident = {
                "time": timestamp,
                "diagnosis": diagnosis,
                "action_taken": "Pending Approval",
                "verified": False
            }

            # Tiered Autonomy Guardrail
            if diagnosis["risk_level"] == "LOW":
                print("🤖 Low-risk fix authorized. Executing auto-healing...")
                execute_recovery()
                time.sleep(2)
                # Safe verification check (never crashes on slow Windows port bind)
                try:
                    verify = requests.get(f"{TARGET_URL}/health", timeout=3).status_code == 200
                except requests.exceptions.RequestException:
                    verify = False
                incident["action_taken"] = f"Auto-Executed: {diagnosis['recommended_action']}"
                incident["verified"] = verify
                state["status"] = "HEALTHY" if verify else "CRITICAL"
            else:
                state["pending_approval"] = incident

            state["incidents"].insert(0, incident)

        save_state(state)
        time.sleep(4)

if __name__ == "__main__":
    run_sentinel_loop()