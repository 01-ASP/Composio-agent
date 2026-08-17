"""
Composio App Research Agent
============================
For each app in APPS list, this script:
1. Uses Composio's search toolkit to find the app's docs / auth info
2. Uses Groq (Llama 3.3) to read those results and extract structured facts
3. Saves everything to results.json and results.csv

Run with:  python3 research_agent.py
"""

import os
import json
import csv
import time
from dotenv import load_dotenv

load_dotenv()

from composio import Composio
from groq import Groq

COMPOSIO_API_KEY = os.environ["COMPOSIO_API_KEY"]
GROQ_API_KEY = os.environ["GROQ_API_KEY"]

composio = Composio(api_key=COMPOSIO_API_KEY)
groq_client = Groq(api_key=GROQ_API_KEY)

USER_ID = "researcher"  # arbitrary id Composio uses to track this "user" session

# ---------------------------------------------------------------------------
# 1. THE 100 APPS (paste from assignment, kept as (name, hint_url) tuples)
# ---------------------------------------------------------------------------
APPS = [
    ("Salesforce", "salesforce.com"), ("HubSpot", "hubspot.com"), ("Pipedrive", "pipedrive.com"),
    ("Attio", "attio.com"), ("Twenty", "twenty.com"), ("Podio", "podio.com"),
    ("Zoho CRM", "zoho.com/crm"), ("Close", "close.com"), ("Copper", "copper.com"),
    ("DealCloud", "api.docs.dealcloud.com"),
    ("Zendesk", "zendesk.com"), ("Intercom", "intercom.com"), ("Freshdesk", "freshdesk.com"),
    ("Front", "front.com"), ("Pylon", "usepylon.com"), ("LiveAgent", "liveagent.com"),
    ("Plain", "plain.com"), ("Help Scout", "helpscout.com"), ("Gorgias", "gorgias.com"),
    ("Gladly", "gladly.com"),
    ("Slack", "slack.com"), ("Twilio", "twilio.com"), ("Zoho Cliq", "zoho.com/cliq"),
    ("Lark", "open.larksuite.com"), ("Pumble", "pumble.com"), ("Discord", "discord.com"),
    ("Telegram", "core.telegram.org"), ("WhatsApp Business", "developers.facebook.com/docs/whatsapp"),
    ("Aircall", "aircall.io"), ("Vonage", "developer.vonage.com"),
    ("Google Ads", "developers.google.com/google-ads"), ("Meta Ads", "developers.facebook.com/docs/marketing-apis"),
    ("LinkedIn Ads", "learn.microsoft.com/linkedin/marketing"), ("GoHighLevel", "highlevel.stoplight.io"),
    ("Mailchimp", "mailchimp.com/developer"), ("Klaviyo", "developers.klaviyo.com"),
    ("systeme.io", "systeme.io"), ("Pinterest", "developers.pinterest.com"),
    ("Threads", "developers.facebook.com/docs/threads"), ("SendGrid", "sendgrid.com"),
    ("Shopify", "shopify.dev"), ("WooCommerce", "woocommerce.com/document/woocommerce-rest-api"),
    ("BigCommerce", "developer.bigcommerce.com"), ("Salesforce Commerce Cloud", "developer.salesforce.com/docs/commerce"),
    ("Magento", "developer.adobe.com/commerce"), ("Squarespace", "developers.squarespace.com"),
    ("Ecwid", "api-docs.ecwid.com"), ("Gumroad", "gumroad.com/api"),
    ("Amazon Selling Partner", "developer-docs.amazon.com/sp-api"), ("fanbasis", "fanbasis.com"),
    ("DataForSEO", "docs.dataforseo.com"), ("SE Ranking", "seranking.com/api"),
    ("Ahrefs", "ahrefs.com/api"), ("MrScraper", "docs.mrscraper.com"),
    ("Apify", "docs.apify.com"), ("Firecrawl", "firecrawl.dev"),
    ("Bright Data", "brightdata.com"), ("Sherlock", "github.com/sherlock-project/sherlock"),
    ("Waterfall.io", "waterfall.io"), ("Clay", "clay.com"),
    ("GitHub", "docs.github.com/rest"), ("Vercel", "vercel.com/docs/rest-api"),
    ("Netlify", "docs.netlify.com/api"), ("Cloudflare", "developers.cloudflare.com/api"),
    ("Supabase", "supabase.com/docs"), ("Neo4j", "neo4j.com/docs/api"),
    ("Snowflake", "docs.snowflake.com"), ("MongoDB Atlas", "mongodb.com/docs/atlas/api"),
    ("Datadog", "docs.datadoghq.com/api"), ("Sentry", "docs.sentry.io/api"),
    ("Notion", "developers.notion.com"), ("Airtable", "airtable.com/developers"),
    ("Linear", "developers.linear.app"), ("Jira", "developer.atlassian.com"),
    ("Asana", "developers.asana.com"), ("Monday.com", "developer.monday.com"),
    ("ClickUp", "clickup.com/api"), ("Coda", "coda.io/developers"),
    ("Smartsheet", "smartsheet.com/developers"), ("Harvest", "help.getharvest.com/api-v2"),
    ("Stripe", "stripe.com/docs/api"), ("Plaid", "plaid.com/docs"),
    ("Binance", "binance-docs.github.io"), ("Paygent Connect", "paygent"),
    ("iPayX", "ipayx.ai/docs"), ("QuickBooks", "developer.intuit.com"),
    ("Xero", "developer.xero.com"), ("Brex", "developer.brex.com"),
    ("Ramp", "docs.ramp.com"), ("PitchBook", "pitchbook.com"),
    ("NotebookLM", "cloud.google.com/gemini"), ("Otter AI", "help.otter.ai"),
    ("Fathom", "fathom.video"), ("Consensus", "consensus.app"),
    ("Reducto", "reducto.ai"), ("Devin", "docs.devin.ai"),
    ("higgsfield", "higgsfield.ai/cli"), ("Mermaid CLI", "github.com/mermaid-js/mermaid-cli"),
    ("YouTube Transcript", "transcriptapi.com"), ("Grain", "grain.com"),
]

CATEGORY_MAP = {}
_cats = [
    "CRM and Sales", "Support and Helpdesk", "Communications and Messaging",
    "Marketing, Ads, Email and Social", "Ecommerce", "Data, SEO and Scraping",
    "Developer, Infra and Data platforms", "Productivity and Project Management",
    "Finance and Fintech", "AI, Research and Media-native",
]
for i, (name, _) in enumerate(APPS):
    CATEGORY_MAP[name] = _cats[i // 10]


EXTRACTION_PROMPT = """You are researching software apps to determine if they can be built into AI agent toolkits.

App name: {app_name}
Hint URL: {hint_url}
Category: {category}

Here is web search context about this app's API and docs:
---
{search_context}
---

Based on the above, respond with ONLY a JSON object (no markdown, no extra text) with these exact keys:
{{
  "one_line_description": "what the app does, one line",
  "auth_method": "OAuth2 | API key | Basic | token | other | unknown",
  "access_type": "self-serve | gated | unknown",
  "access_evidence": "one short sentence on why you said self-serve or gated",
  "api_surface": "brief description of REST/GraphQL API breadth, or 'none found'",
  "has_mcp": "yes | no | unknown",
  "buildability_verdict": "yes | no | partial",
  "buildability_blocker": "main blocker if not fully buildable, else empty string",
  "evidence_url": "the most relevant doc URL from the context above",
  "confidence": "high | medium | low"
}}
"""


def search_app(app_name: str, hint_url: str) -> str:
    """Use Composio's Tavily search tool to find info about this app's API/auth."""
    query = f"{app_name} API documentation authentication OAuth API key developer docs"
    try:
        result = composio.tools.execute(
            "COMPOSIO_SEARCH_TAVILY",
            user_id=USER_ID,
            arguments={
                "query": query,
                "max_results": 5,
                "search_depth": "advanced",
                "include_answer": True,
                "include_raw_content": True,
            },
            dangerously_skip_version_check=True,
        )
        return json.dumps(result)[:6000]  # cap context size
    except Exception as e:
        return f"[search error: {e}]"


def extract_fields(app_name, hint_url, category, search_context) -> dict:
    """Ask Groq to read the search context and return structured fields.
    Retries with backoff if we hit a rate limit (429)."""
    prompt = EXTRACTION_PROMPT.format(
        app_name=app_name, hint_url=hint_url, category=category,
        search_context=search_context,
    )
    max_retries = 5
    for attempt in range(max_retries):
        try:
            resp = groq_client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
            )
            text = resp.choices[0].message.content.strip()
            if text.startswith("```"):
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
            return json.loads(text)
        except Exception as e:
            err_str = str(e)
            if "429" in err_str or "rate limit" in err_str.lower():
                wait_time = 15 * (attempt + 1)  # 15s, 30s, 45s, 60s, 75s
                print(f"  Rate limited on {app_name}, waiting {wait_time}s (attempt {attempt+1}/{max_retries})...")
                time.sleep(wait_time)
                continue
            else:
                return {"error": str(e)}
    return {"error": "Max retries exceeded due to rate limiting"}


def research_one_app(app_name: str, hint_url: str) -> dict:
    category = CATEGORY_MAP.get(app_name, "unknown")
    search_context = search_app(app_name, hint_url)
    fields = extract_fields(app_name, hint_url, category, search_context)
    fields["app_name"] = app_name
    fields["category"] = category
    fields["hint_url"] = hint_url
    return fields


def main():
    results = []
    for i, (name, hint) in enumerate(APPS):
        print(f"[{i+1}/100] Researching {name}...")
        result = research_one_app(name, hint)
        results.append(result)
        time.sleep(2)  # gentle on rate limits

        # save incrementally so a crash doesn't lose progress
        with open("results.json", "w") as f:
            json.dump(results, f, indent=2)

    # write CSV too
    if results:
        keys = sorted({k for r in results for k in r.keys()})
        with open("results.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(results)

    print(f"\nDone. Researched {len(results)} apps. See results.json / results.csv")


if __name__ == "__main__":
    main()
