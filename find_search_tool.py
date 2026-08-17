import os
from dotenv import load_dotenv
load_dotenv()
from composio import Composio

composio = Composio(api_key=os.environ["COMPOSIO_API_KEY"])

# List tools in the composio_search toolkit
try:
    tools = composio.tools.get(user_id="researcher", toolkits=["composio_search"])
    print("Tools found in composio_search toolkit:")
    for t in tools:
        print(t)
except Exception as e:
    print("Error listing toolkit tools:", repr(e))

print("\n--- Trying general search for 'search' ---")
try:
    tools2 = composio.tools.get(user_id="researcher", search="search")
    print(tools2)
except Exception as e:
    print("Error searching tools:", repr(e))