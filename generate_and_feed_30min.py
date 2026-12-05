import os
import json
import time
import random
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor
from google import genai

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

KB_DIR = "knowledge_base"
os.makedirs(KB_DIR, exist_ok=True)

# 1. Core SRE Failure Archetypes
SCENARIOS = [
    ("INC-001", "payment-api", "OutOfMemoryError: Java heap space / worker thread pool exhausted", "restart_service", "LOW", "RAM > 92%, GC pause > 4500ms, HTTP 502 Bad Gateway"),
    ("INC-002", "payment-api", "NullPointerException in CheckoutController v2.4.1 post-deploy", "rollback_deployment", "HIGH", "HTTP 500 error rate spiked from 0.02% to 18.4% immediately after CI/CD rollout"),
    ("INC-003", "orders-db", "FATAL: remaining connection slots are reserved for non-replication superuser", "flush_idle_connections", "HIGH", "PostgreSQL active connections at 500/500, p99 query latency 8200ms"),
    ("INC-004", "api-gateway", "Upstream worker_connections (10240) are not enough while connecting to upstream", "scale_out_replicas", "LOW", "CPU at 96%, ingress queue depth 4,200 requests, p99 latency 3100ms"),
    ("INC-005", "logging-worker", "OSError: [Errno 28] No space left on device: '/var/log/containers'", "purge_temp_logs_and_cache", "LOW", "Disk utilization 99.4%, FluentBit buffer flush failing"),
    ("INC-006", "stripe-connector", "SSLError: HTTPSConnectionPool(host='api.stripe.com', port=443): Read timed out", "activate_circuit_breaker_fallback", "LOW", "Upstream gateway HTTP 503 rate > 45%, circuit breaker half-open"),
    ("INC-007", "auth-service", "Deadlock detected waiting on MutexLock in TokenValidationCache", "restart_upstream_auth_service", "LOW", "Downstream inventory-service and cart-service timing out after 3000ms"),
    ("INC-008", "product-catalog-cache", "Redis MISCONF / Cache hit ratio dropped from 94% to 6%", "warm_cache_and_enable_jitter", "LOW", "Simultaneous TTL expiration causing 14,000 QPS read storm on catalog-db"),
    ("INC-009", "api-gateway", "WAF Anomaly: 48,000 req/min POST /api/v1/login from ASN 14061", "apply_waf_ip_rate_limit", "HIGH", "HTTP 401/403 spike by 900%, legitimate user auth latency degraded"),
    ("INC-010", "ingress-lb", "TLS handshake error: x509: certificate has expired or is not yet valid", "force_tls_cert_renewal", "HIGH", "cert-manager ACME HTTP-01 challenge failed; HTTPS traffic failing"),
    ("INC-011", "notification-worker", "Kafka ConsumerGroup 'email-dispatch' lag > 250,000 offsets on partition 3", "move_poison_message_to_dlq_and_restart", "LOW", "DeserializationException on malformed JSON payload blocking partition consumer"),
    ("INC-012", "coredns-cluster", "Temporary failure in name resolution (EAI_AGAIN) for orders-db.internal", "flush_dns_cache_and_restart_resolver", "LOW", "CoreDNS pod OOMKilled; UDP port 53 packet drops at 22%")
]

print("⚙️ Step 1: Generating 10 large SRE dataset files (~180 MB total)...")
base_time = datetime(2026, 1, 1, 0, 0, 0)
generated_files = []

for batch in range(1, 11):
    filepath = os.path.join(KB_DIR, f"sre_historical_telemetry_part_{batch:02d}.txt")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(f"=== PROJECT SENTINEL ENTERPRISE SRE KNOWLEDGE ARCHIVE - PART {batch}/10 ===\n\n")
        # Write 45,000 detailed incident records per file (~18 MB per file)
        for i in range(45000):
            inc_id, comp, err, action, risk, telemetry = random.choice(SCENARIOS)
            ts = (base_time + timedelta(seconds=(batch * 45000 + i) * 3)).isoformat()
            cpu = round(random.uniform(78.0, 99.8), 1)
            ram = round(random.uniform(80.0, 99.5), 1)
            f.write(
                f"[{ts}] RECORD #{batch}-{i:05d} | ID:{inc_id} | SERVICE:{comp} | CPU:{cpu}% | RAM:{ram}%\n"
                f"  TELEMETRY_SIGNATURE: {telemetry}\n"
                f"  ROOT_CAUSE_DIAGNOSIS: {err}\n"
                f"  AUTHORIZED_REMEDIATION: {action} (RISK_TIER: {risk})\n"
                f"  VERIFICATION_CRITERIA: Confirm HTTP 200 /health for 30s and CPU/RAM < 70%.\n"
                f"--------------------------------------------------------------------------------\n"
            )
    size_mb = round(os.path.getsize(filepath) / (1024 * 1024), 1)
    print(f"  ✔ Created {filepath} ({size_mb} MB)")
    generated_files.append(filepath)

# 2. Create Gemini File Search Store
print("\n📦 Step 2: Creating Gemini File Search Store...")
store = client.file_search_stores.create(
    config={"display_name": "Sentinel_Enterprise_SRE_Archive"}
)
print(f"🔑 COPY THIS STORE ID INTO sentinel_agent.py RIGHT NOW:\n{store.name}\n")

# 3. Upload files in parallel (4 workers)
def upload_file(path):
    name = os.path.basename(path)
    print(f"⬆️ Uploading {name} to Google Cloud...")
    op = client.file_search_stores.upload_to_file_search_store(
        file=path,
        file_search_store_name=store.name,
        config={
            "display_name": name,
            "mime_type": "text/plain",
            "chunking_config": {
                "white_space_config": {
                    "max_tokens_per_chunk": 512,
                    "max_overlap_tokens": 50
                }
            }
        }
    )
    return (name, op)

start_time = time.time()
with ThreadPoolExecutor(max_workers=4) as executor:
    pending = list(executor.map(upload_file, generated_files))

print("\n⏳ All 10 files (~180 MB) uploaded! Google Cloud is now indexing them.")
print("👉 Minimize this terminal and work on your slides, UI, or Render deployment!\n")

# 4. Monitor background indexing progress
while pending:
    still_running = []
    for name, op in pending:
        updated_op = client.operations.get(op)
        if updated_op.done:
            elapsed = round((time.time() - start_time) / 60, 1)
            print(f"✅ Finished indexing {name} ({elapsed} mins elapsed)")
        else:
            still_running.append((name, updated_op))
    pending = still_running
    if pending:
        elapsed = round((time.time() - start_time) / 60, 1)
        print(f"... {len(pending)}/10 archives still indexing in cloud ({elapsed} mins elapsed). Checking again in 20s...")
        time.sleep(20)

total_mins = round((time.time() - start_time) / 60, 1)
print(f"\n🎉 COMPLETE! All 450,000 SRE records indexed in {total_mins} minutes!")
print(f"Store ID: {store.name}")
