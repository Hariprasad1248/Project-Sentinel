import os
import time
from google import genai

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# Verify file exists and is not empty
if not os.path.exists("sre_runbook.json") or os.path.getsize("sre_runbook.json") == 0:
    print("❌ Error: sre_runbook.json is missing or empty! Paste the JSON data and press Ctrl+S first.")
    exit()

print("Creating Gemini File Search Store...")
store = client.file_search_stores.create(
    config={"display_name": "Project_Sentinel_SRE_Runbooks"}
)

print("Uploading and indexing sre_runbook.json...")
op = client.file_search_stores.upload_to_file_search_store(
    file="sre_runbook.json",
    file_search_store_name=store.name,
    config={
        "display_name": "SRE Incident Runbooks",
        "mime_type": "text/plain"
    }
)

while not op.done:
    time.sleep(2)
    op = client.operations.get(op)

print("\n✅ Dataset indexed!")
print(f"COPY THIS ID:\n{store.name}")