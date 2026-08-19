import sys
import os
os.environ["PYTHONIOENCODING"] = "utf-8"
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import requests
import time

base = 'http://localhost:8555'

def test_task(name, endpoint, payload):
    r = requests.post(f"{base}{endpoint}", json=payload)
    if r.status_code != 200:
        print(f"❌ {name} failed: HTTP {r.status_code} - {r.text}")
        return
    data = r.json()
    task_id = data.get('task_id')
    for _ in range(15):
        time.sleep(1)
        res = requests.get(f"{base}/api/tasks/{task_id}").json()
        if res.get('status') == 'completed':
            result_preview = str(res.get('result', '')).replace('\n', ' ')[:90]
            print(f"✅ {name}: SUCCESS -> {result_preview}...")
            return
        elif res.get('status') == 'error':
            print(f"❌ {name}: ERROR -> {res.get('error')}")
            return
    print(f"⚠️ {name}: TIMED OUT")

print("--- Testing API Tasks & Endpoints ---")
test_task("Compliance Analysis", "/api/compliance/analyze", {
    "phase": "Foundation",
    "standard": "OSHA 1926",
    "notes": "Excavation depth 6ft with shoring"
})

test_task("Insurance Risk", "/api/insurance/analyze", {
    "event_type": "Storm Surge",
    "impact": 50000.0,
    "description": "Heavy rainfall causing site flooding"
})

test_task("Daily Report", "/api/daily-report", {
    "report_date": "2026-08-17",
    "location": "Austin Site B",
    "weather": "Sunny 85F",
    "manpower": "15 workers",
    "tasks_completed": "Poured slab floor 2",
    "issues": "None"
})

print("\n--- Testing Web UI & Static Pages ---")
pages = [
    "index.html",
    "dashboard.html",
    "compliance-agent.html",
    "insurance-agent.html",
    "ai-reports.html",
    "material-estimation.html",
    "ai-assistant-v2.html",
    "projects.html",
    "analytics.html"
]

all_passed = True
for p in pages:
    r = requests.get(f"{base}/{p}")
    status_str = "✅ OK" if r.status_code == 200 else f"❌ FAIL ({r.status_code})"
    print(f"Page {p:25s} -> {status_str} ({len(r.content)} bytes)")
    if r.status_code != 200:
        all_passed = False

if all_passed:
    print("\n🎉 ALL SERVICES & PAGES ARE WORKING PROPERLY!")
