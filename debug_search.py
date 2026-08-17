import os
from dotenv import load_dotenv
load_dotenv()
from composio import Composio

composio = Composio(api_key=os.environ["COMPOSIO_API_KEY"])

try:
    result = composio.tools.execute(
        "COMPOSIO_SEARCH_TAVILY",
        user_id="researcher",
        arguments={
            "query": "HubSpot API documentation authentication OAuth API key developer docs",
            "max_results": 5,
            "search_depth": "advanced",
            "include_answer": True,
            "include_raw_content": True,
        },
        dangerously_skip_version_check=True,
    )
    print("RAW RESULT:")
    print(result)
except Exception as e:
    print("SEARCH FAILED WITH ERROR:")
    print(repr(e))