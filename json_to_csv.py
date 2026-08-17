"""
Converts an existing results.json into results.csv.
Use this if research_agent.py already finished and saved results.json,
but crashed only at the CSV-writing step.
"""
import json
import csv

with open("results.json", "r", encoding="utf-8") as f:
    results = json.load(f)

keys = sorted({k for r in results for k in r.keys()})
with open("results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=keys)
    writer.writeheader()
    writer.writerows(results)

print(f"Wrote results.csv with {len(results)} rows.")