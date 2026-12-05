import logging
from fastapi import FastAPI, HTTPException

logging.basicConfig(
    filename="target_app.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

app = FastAPI(title="Payment Microservice")

chaos_state = {"mode": "healthy"}
memory_hog = []

SCENARIOS = {
    "memory_leak": {
        "status_code": 500,
        "log": "CRITICAL: Payment Service unresponsive - OutOfMemoryError: Python heap space exceeded (98.7% RAM)",
        "detail": "OutOfMemoryError: Python heap space exceeded",
    },
    "db_pool": {
        "status_code": 503,
        "log": "ERROR: psycopg2.OperationalError: FATAL: remaining connection slots are reserved for superuser",
        "detail": "DB Connection Pool Exhausted (100/100 active connections)",
    },
    "rate_limit": {
        "status_code": 429,
        "log": "ERROR: UpstreamGatewayTimeout: 429 Too Many Requests from stripe-payment-gateway",
        "detail": "Upstream API Rate-Limit Storm (429 Too Many Requests)",
    },
    "ssl_drift": {
        "status_code": 502,
        "log": "CRITICAL: SSLCertVerificationError: [SSL: CERTIFICATE_VERIFY_FAILED] certificate has expired",
        "detail": "TLS/SSL Certificate Expired on payment-auth-mtls",
    },
}


@app.get("/")
def root_status():
    return {"service": "Payment Microservice", "health_endpoint": "/health", "status": "online"}


@app.get("/health")
def health_check():
    mode = chaos_state["mode"]
    if mode != "healthy":
        err = SCENARIOS.get(mode, SCENARIOS["memory_leak"])
        logging.error(err["log"])
        raise HTTPException(status_code=err["status_code"], detail=err["detail"])

    logging.info("INFO: Health check passed - latency 12ms")
    return {"status": "healthy", "service": "payment-api", "mode": "healthy"}


@app.post("/chaos/{mode}")
def trigger_chaos(mode: str):
    if mode not in SCENARIOS:
        raise HTTPException(status_code=400, detail=f"Unknown mode. Choose from: {list(SCENARIOS.keys())}")

    chaos_state["mode"] = mode
    if mode == "memory_leak":
        memory_hog.extend(["X" * 1024 * 1024 for _ in range(50)])

    logging.warning(f"CHAOS INJECTED: {mode}")
    return {"status": "chaos_injected", "mode": mode}


@app.post("/simulate-failure")
def trigger_failure():
    return trigger_chaos("memory_leak")


@app.post("/recover")
def recover_service():
    chaos_state["mode"] = "healthy"
    memory_hog.clear()
    logging.info("RECOVERY: Service state reset to healthy and memory freed")
    return {"status": "recovered", "mode": "healthy"}