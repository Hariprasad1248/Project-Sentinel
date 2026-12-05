import logging
import time
from fastapi import FastAPI, HTTPException

# Configure logging to a file so Sentinel can read it
logging.basicConfig(
    filename="target_app.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

app = FastAPI(title="Payment Microservice")
is_healthy = True
memory_hog = []

@app.get("/health")
def health_check():
    if not is_healthy:
        logging.error("CRITICAL: Payment Service unresponsive - Memory exhaustion & 502 Bad Gateway")
        raise HTTPException(status_code=500, detail="Service Unhealthy: Memory Exhausted")
    logging.info("INFO: Health check passed - latency 12ms")
    return {"status": "healthy", "service": "payment-api"}

@app.post("/simulate-failure")
def trigger_failure():
    global is_healthy, memory_hog
    is_healthy = False
    # Simulate memory spike
    memory_hog.append("X" * 50_000_000)
    logging.error("ERROR: OutOfMemoryError in checkout_worker() - thread pool exhausted")
    return {"message": "Failure injected into Payment Service!"}

@app.post("/recover")
def recover_service():
    global is_healthy, memory_hog
    is_healthy = True
    memory_hog.clear()
    logging.info("RECOVERY: Service memory cleared and worker pool restarted.")
    return {"message": "Payment Service recovered!"}