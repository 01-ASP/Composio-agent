# Composio App Research Agent

Researches 100 apps to determine authentication method, self-serve vs
gated access, API surface, MCP availability, and buildability as an AI
agent toolkit.

**How it works:** for each app, the agent calls Composio's `COMPOSIO_SEARCH_TAVILY`
tool via the Composio SDK to pull live web search results about the app's
docs and auth. Those results are then passed to Groq (`openai/gpt-oss-120b`)
with a fixed extraction prompt, which returns structured JSON — auth method,
access type, API surface, MCP status, buildability verdict, evidence URL,
and a confidence score.

## Setup

1. Clone the repo
   ```
   git clone https://github.com/01-ASP/Composio-agent.git
   cd Composio-agent
   ```

2. Install dependencies
   ```
   pip install -r requirements.txt
   ```

3. Create a `.env` file in the repo root with two keys:
   ```
   COMPOSIO_API_KEY=your_composio_key_here
   GROQ_API_KEY=your_groq_key_here
   ```
   - Composio key: from your Composio dashboard (free tier works)
   - Groq key: from console.groq.com (free tier works)

## Run

Run the full research pass across all 100 apps:
```
python3 research_agent.py
```

This takes a while — there's a 2-second pause between apps to stay under
rate limits, plus automatic retries (up to 5, with 15s/30s/45s/60s/75s
backoff) if Groq returns a 429. Progress is saved incrementally to
`results.json` after every app, so a crash or interrupt doesn't lose work —
just re-run the script and it will continue building the file.

If some apps still fail after retries, they're saved into `results.json`
with `{"error": "Max retries exceeded due to rate limiting"}` instead of
real fields, rather than being dropped. Re-run just those with:
```
python3 retry_failed.py
```

Once you have a `results.json` you're happy with:
```
python3 analyze_patterns.py      # aggregate stats: auth split, easy wins, blockers
python3 compare_verification.py  # compares a sample against hand-checked docs
python3 check_quality.py         # flags missing/low-confidence fields
python3 json_to_csv.py           # results.json -> results.csv
```

## Output files

- `results.json` — one structured record per app (raw agent output)
- `results.csv` — same data, spreadsheet-friendly
- `index.html` — the case study page, built from the above

## Where a human was needed

The agent's accuracy depends entirely on what Tavily's search surfaces in
the first 5 results — for apps with sparse or SEO-cluttered docs, the model
sometimes had to infer auth method from indirect signals rather than an
explicit docs page. These lower-confidence cases are flagged in the
`confidence` field, and were the ones manually cross-checked against
official docs in `compare_verification.py`.
