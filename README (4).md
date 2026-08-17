# App Research Agent

Researches 100 apps (auth method, self-serve vs gated, API surface, buildability)
using Composio (web search tool) + Groq (Llama 3.3, for reading results and extracting structured answers).

## Setup

1. Install Python 3.10+ (you have 3.13.2 — good).
2. In this folder, install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Create a `.env` file in this folder with your keys:
   ```
   COMPOSIO_API_KEY=your_composio_key_here
   GROQ_API_KEY=your_groq_key_here
   ```

## Run

```
python3 research_agent.py
```

This will:
- Loop through all 100 apps
- For each, search the web via Composio's search toolkit
- Send the search results to Groq (Llama 3.3) to extract structured fields
- Save results incrementally to `results.json` (so a crash mid-run doesn't lose progress)
- Write a final `results.csv` at the end

Expect this to take a while (100 apps x ~1-3 seconds each, plus API latency) —
budget 10-20 minutes for the full run.

## Where a human was needed

- Search results are sometimes thin or ambiguous (e.g. apps with unclear docs, or
  apps behind marketing pages instead of real developer docs) — the agent will mark
  these with `confidence: "low"` or `access_type: "unknown"`. These need manual
  follow-up (see verification step below).
- The agent's "buildability_verdict" is its best judgment call, not a guarantee —
  cross-check any "yes" verdicts on apps you plan to actually build.

## Verification

After running, manually pick ~15-20 apps at random from `results.csv`, visit their
real docs pages, and confirm auth_method / access_type / api_surface by hand.
Record hits and misses — this is what proves the agent's output is trustworthy.
