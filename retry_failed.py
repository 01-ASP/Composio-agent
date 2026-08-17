"""
Retries only the apps that errored in results.json (e.g. due to rate limits),
and merges the fixed results back in. Does NOT re-run apps that already succeeded.
"""
import os
import json
import csv
import time
from dotenv import load_dotenv

load_dotenv()

from composio import Composio
from groq import Groq

composio = Composio(api_key=os.environ["COMPOSIO_API_KEY"])
groq_client = Groq(api_key=os.environ["GROQ_API_KEY"])

USER_ID = "researcher"

# Import the same prompt/search/extract logic from the main script
from research_agent import (
    EXTRACTION_PROMPT, search_app, extract_fields, CATEGORY_MAP
)

with open("results.json", "r", encoding="utf-8") as f:
    results = json.load(f)

failed_indices = [i for i, r in enumerate(results) if "error" in r]
print(f"Found {len(failed_indices)} apps that need retrying.\n")

for idx in failed_indices:
    app_name = results[idx]["app_name"]
    hint_url = results[idx].get("hint_url", "")
    category = CATEGORY_MAP.get(app_name, "unknown")

    print(f"Retrying: {app_name}...")
    search_context = search_app(app_name, hint_url)
    fields = extract_fields(app_name, hint_url, category, search_context)
    fields["app_name"] = app_name
    fields["category"] = category
    fields["hint_url"] = hint_url

    results[idx] = fields  # overwrite the failed entry
    time.sleep(8)  # much slower pacing to fully respect rate limits

    # save incrementally
    with open("results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

# rewrite CSV
keys = sorted({k for r in results for k in r.keys()})
with open("results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=keys)
    writer.writeheader()
    writer.writerows(results)

still_failed = [r["app_name"] for r in results if "error" in r]
print(f"\nDone. {len(failed_indices) - len(still_failed)} fixed, {len(still_failed)} still failed.")
if still_failed:
    print("Still failed:", still_failed)