import json
from app import app

client = app.test_client()

print("\n--- 1. Testing GET / ---")
res = client.get("/")
print("Status:", res.status_code)
assert res.status_code == 200
assert b"AERO-QRH" in res.data
print("PASSED GET /")

print("\n--- 2. Testing GET /api/scenarios ---")
res = client.get("/api/scenarios")
print("Status:", res.status_code)
data = res.get_json()
print("Scenarios loaded:", len(data.get("scenarios", [])))
assert res.status_code == 200
assert len(data.get("scenarios", [])) > 0
print("PASSED GET /api/scenarios")

print("\n--- 3. Testing GET /api/scenario/RUNAWAY_STABILIZER ---")
res = client.get("/api/scenario/RUNAWAY_STABILIZER")
print("Status:", res.status_code)
data = res.get_json()
print("Title:", data["data"]["emergency_title"])
print("Memory items count:", len(data["data"]["memory_items"]))
assert res.status_code == 200
print("PASSED GET /api/scenario")

print("\n--- 4. Testing GET /api/telemetry/RUNAWAY_STABILIZER ---")
res = client.get("/api/telemetry/RUNAWAY_STABILIZER")
print("Status:", res.status_code)
data = res.get_json()
print("Telemetry:", data["telemetry"])
assert res.status_code == 200
assert "pitch" in data["telemetry"]
print("PASSED GET /api/telemetry")

print("\n--- 5. Testing POST /api/diagnose with Mistral AI ---")
payload = {
    "symptoms": "Both engines rolled back after bird strike passing 3000 feet, sudden loss of thrust",
    "aircraft": "Airbus A320"
}
res = client.post("/api/diagnose", json=payload)
print("Status:", res.status_code)
data = res.get_json()
print("Diagnosis Title:", data["data"]["emergency_title"])
print("Urgency:", data["data"]["urgency_level"])
print("Voice:", data["data"]["voice_announcement"])
print("Memory items:", len(data["data"]["memory_items"]))
print("Accident case:", data["data"]["historical_accident"]["flight"])
assert res.status_code == 200
assert len(data["data"]["memory_items"]) > 0
print("PASSED POST /api/diagnose")

print("\n--- 6. Testing GET /api/airports/all ---")
res = client.get("/api/airports/all")
print("Status:", res.status_code)
data = res.get_json()
print("Airports count:", len(data.get("airports", [])))
assert res.status_code == 200
assert len(data.get("airports", [])) > 15
print("PASSED GET /api/airports/all")

print("\n--- 7. Testing POST /api/diversion/evaluate ---")
diversion_payload = {
    "lat": 40.7500,
    "lon": -73.9800,
    "altitude_ft": 14000,
    "aircraft": "Boeing 737 MAX 8/9",
    "emergency_type": "DUAL_ENGINE_FAILURE"
}
res = client.post("/api/diversion/evaluate", json=diversion_payload)
print("Status:", res.status_code)
data = res.get_json()
print("Glide Range (NM):", data.get("glide_range_nm"))
print("Candidate Airports:", len(data.get("candidates", [])))
print("Top Airport:", data["candidates"][0]["icao"], data["candidates"][0]["name"])
print("Briefing available:", len(data.get("briefing", "")) > 10)
assert res.status_code == 200
assert data.get("glide_range_nm") > 0
assert len(data.get("candidates", [])) > 0
print("PASSED POST /api/diversion/evaluate")

print("\n===========================================")
print(" ALL 7 TEST SUITES PASSED SUCCESSFULLY!")
print("===========================================\n")

