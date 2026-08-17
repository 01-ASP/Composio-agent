import json

with open("results.json", "r", encoding="utf-8") as f:
    results = json.load(f)

errors = [r for r in results if "error" in r]
successes = [r for r in results if "error" not in r]

print(f"Total apps: {len(results)}")
print(f"Successful: {len(successes)}")
print(f"Errors: {len(errors)}")

if errors:
    print("\n--- Apps that errored ---")
    for r in errors:
        print(f"- {r.get('app_name', '?')}: {r.get('error', '')[:100]}")

if successes:
    confidences = {}
    for r in successes:
        c = r.get("confidence", "unknown")
        confidences[c] = confidences.get(c, 0) + 1
    print("\n--- Confidence breakdown ---")
    for k, v in confidences.items():
        print(f"{k}: {v}")

    unknowns = [r for r in successes if r.get("access_type") == "unknown" or r.get("auth_method") == "unknown"]
    print(f"\nEntries with unknown access_type or auth_method: {len(unknowns)}")