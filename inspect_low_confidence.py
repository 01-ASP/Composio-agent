import json

with open("results.json", "r", encoding="utf-8") as f:
    results = json.load(f)

low_conf = [r for r in results if r.get("confidence") == "low"]

print(f"Showing 5 low-confidence apps in full detail:\n")
for r in low_conf[:5]:
    print(f"App: {r.get('app_name')}")
    print(f"  auth_method: {r.get('auth_method')}")
    print(f"  access_type: {r.get('access_type')}")
    print(f"  api_surface: {r.get('api_surface')}")
    print(f"  evidence_url: {r.get('evidence_url')}")
    print()