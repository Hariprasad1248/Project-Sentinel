import os
from supabase import create_client, Client

_raw_url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
if _raw_url.endswith("/rest/v1"):
    _raw_url = _raw_url[: -len("/rest/v1")]

SUPABASE_URL = _raw_url
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "").strip()

_client: Client | None = None


def get_db() -> Client | None:
    global _client
    if _client is None and SUPABASE_URL and SUPABASE_KEY:
        _client = create_client(SUPABASE_URL, SUPABASE_KEY)
    return _client


def get_config() -> dict:
    db = get_db()
    default = {
        "id": 1,
        "status": "HEALTHY",
        "auto_heal": True,
        "approved_fix": False,
        "webhook_url": "",
        "pending_incident": None,
    }
    if not db:
        return default
    try:
        res = db.table("sentinel_config").select("*").eq("id", 1).execute()
        if res.data:
            return res.data[0]
    except Exception as e:
        print(f"[DB Warning] get_config: {e}")
    return default


def update_config(fields: dict):
    db = get_db()
    if not db:
        return
    try:
        db.table("sentinel_config").update(fields).eq("id", 1).execute()
    except Exception as e:
        print(f"[DB Warning] update_config: {e}")


def get_targets() -> list[dict]:
    db = get_db()
    fallback = [
        {
            "id": 1,
            "name": "Payment Microservice (Local)",
            "url": "http://127.0.0.1:8000/health",
            "is_local_chaos": True,
            "remediation_webhook": "",
        }
    ]
    if not db:
        return fallback
    try:
        res = db.table("sentinel_targets").select("*").order("id").execute()
        return res.data or fallback
    except Exception:
        return fallback


def add_target(name: str, url: str, remediation_webhook: str = ""):
    db = get_db()
    if not db:
        return
    try:
        db.table("sentinel_targets").upsert(
            {
                "name": name.strip(),
                "url": url.strip(),
                "is_local_chaos": False,
                "remediation_webhook": remediation_webhook.strip(),
            },
            on_conflict="url",
        ).execute()
    except Exception as e:
        print(f"[DB Warning] add_target: {e}")


def delete_target(target_id: int):
    db = get_db()
    if db:
        try:
            db.table("sentinel_targets").delete().eq("id", target_id).execute()
        except Exception as e:
            print(f"[DB Warning] delete_target: {e}")


def log_incident(record: dict):
    db = get_db()
    if not db:
        return
    try:
        db.table("sentinel_incidents").insert(record).execute()
    except Exception as e:
        print(f"[DB Warning] log_incident: {e}")


def get_incidents(limit: int = 25) -> list[dict]:
    db = get_db()
    if not db:
        return []
    try:
        res = db.table("sentinel_incidents").select("*").order("id", desc=True).limit(limit).execute()
        return res.data or []
    except Exception:
        return []


def clear_incidents():
    db = get_db()
    if db:
        try:
            db.table("sentinel_incidents").delete().gt("id", 0).execute()
        except Exception as e:
            print(f"[DB Warning] clear_incidents: {e}")