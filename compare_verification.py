import json

with open("results.json", "r", encoding="utf-8") as f:
    results = json.load(f)

verified_apps = [
    "HubSpot", "Intercom", "Slack", "Twilio", "Mailchimp", "Klaviyo",
    "Shopify", "WooCommerce", "Apify", "Firecrawl", "GitHub", "Notion",
    "Linear", "Stripe", "Otter AI"
]

for app in verified_apps:
    match = next((r for r in results if r.get("app_name") == app), None)
    if not match:
        print(f"{app}: NOT FOUND IN RESULTS")
        continue
    print(f"=== {app} ===")
    print(f"  auth_method: {match.get('auth_method')}")
    print(f"  access_type: {match.get('access_type')}")
    print(f"  api_surface: {match.get('api_surface')}")
    print(f"  has_mcp: {match.get('has_mcp')}")
    print(f"  buildability_verdict: {match.get('buildability_verdict')}")
    print(f"  confidence: {match.get('confidence')}")
    print()