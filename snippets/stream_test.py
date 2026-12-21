import os

from dotenv import load_dotenv
from openai import OpenAI

from tools import TOOLS

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

while True:
    user_input = input("\n🥸  Rick: ")
    if user_input.lower() in ["exit", "quit", "q", "bye"]:
        break

    stream = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[{"role": "user", "content": user_input}],
        tools=TOOLS,
        stream=True
    )
    for event in stream:
        delta = event.choices[0].delta
        if delta.content:
            print(delta.content, end="", flush=True)

