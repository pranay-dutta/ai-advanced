import os
from types import SimpleNamespace

from dotenv import load_dotenv
from openai import OpenAI

from tools import TOOLS

load_dotenv()

client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))

while True:
    user_input = input("\n🥸  Rick: ")
    if user_input.lower() in ["exit", "quit", "q", "bye"]:
        break

    stream = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[{"role": "user", "content": user_input}],
        tools=TOOLS,
        stream=True,
    )
    calls = {}
    for event in stream:
        if not event.choices:
            continue
        delta = event.choices[0].delta

        for tool_call in delta.tool_calls or []:
            obj = calls.setdefault(
                tool_call.index,
                SimpleNamespace(id=None, function=SimpleNamespace(name="", arguments="")),
            )

            if tool_call.id:
                obj.id = tool_call.id
            if tool_call.function and tool_call.function.name:
                obj.function.name += tool_call.function.name
            if tool_call.function and tool_call.function.arguments:
                obj.function.arguments += tool_call.function.arguments

    calls_list = []
    for key in sorted(calls):
        calls_list.append(calls[key])

    print(calls_list)
