import requests
import json

from datetime import datetime
from zoneinfo import ZoneInfo

from utils.utilities import log
from snippets.rag import search


def get_current_time():
    return datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m-%d %H:%M:%S")


def get_current_weather(city: str):
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=10)
    response.raise_for_status()  # will raise an HTTPError if the request fails
    return response.text


def get_user_city():
    return "Mumbai"


def search_knowledge_base(query):
    results = search(query, 2)

    log(f" Knowledge Base search: {query}" )
    for r in results:
        log(f"  {r['score']:.2f} - {r['source']}  #{r['chunk_id']}")

    blocks = []
    for r in results:
        source_file_name = r["source"]
        chunk_id = r["chunk_id"]
        text = r["text"]

        header = f"[{source_file_name} #{chunk_id}]"
        block = f"{header}\n{text}"
        blocks.append(block)

    return "\n\n".join(blocks)


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Returns the current date and time, call this tool when the user asks for time or date.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_weather",
            "description": """
                Get the current real-time weather for a city. 
                MUST be called whenever the user asks about 
                current weather or follows up with another city 
                in an existing weather conversation.
            """,
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The name of the city to get the weather for.",
                    },
                },
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_user_city",
            "description": """
                Returns the city name, call this tool when the user asks for my home,
                my city, or current city, current location or the city.
            """,
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": """
                Searches the Zorvex Technologies comapany knowledge base: leave, medical, HR, hiring, tech, incident
                reports and travel expense policies. Use it for any question about company policies or documents.
                Returns the most relevant passages with their source.
            """,
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The users's question, rewritten as a short, self-contained search query.",
                    },
                },
                "required": ["query"],
            },
        },
    }
]

FUNCTION_NAME_TO_FUNCTION_MAP = {
    "get_current_time": get_current_time,
    "get_current_weather": get_current_weather,
    "get_user_city": get_user_city,
    "search_knowledge_base": search_knowledge_base,
}


def run_tool(tool_call):
    func_name = tool_call.function.name
    func_args = {}

    try:
        func_args = json.loads(tool_call.function.arguments or "{}")
        log(f"🔨 {func_name}({func_args})")
        fn = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
        result = fn(**func_args)
    except Exception as e:
        result = f"Error calling tool {func_name}: {e}"

    log(f"   ↳ {result}")
    return result
