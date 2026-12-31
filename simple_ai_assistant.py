# Standard library imports
import os
import atexit
from types import SimpleNamespace

# Third-party imports
from openai import OpenAI
from dotenv import load_dotenv

# Local module imports
import mcp_client # custom module for interacting with the MCP server
import long_term_memory
from system_prompt import SYSTEM_PROMPT
from utils.utilities import log, log_thinking, append_message
from tools import TOOLS as LOCAL_TOOLS, run_tool as run_local_tool
from memory import list_chats, load_chat, save_chat

load_dotenv()  # looks for .env file


client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY"),
)

long_term_memory.init_db() # Initialize the long-term memory database

mcp_client.start() # start the MCP server in the background
atexit.register(mcp_client.stop) # ensure the MCP server is stopped when the script exits

TOOLS = LOCAL_TOOLS + mcp_client.TOOLS

messages = []
chat_file_path = None
MAX_STEPS = 5

# run local or MCP tool based on the tool name
def run_tool(tool_call):
    if tool_call.function.name in mcp_client.NAMES:
        return mcp_client.run_tool(tool_call)
    return run_local_tool(tool_call)


# Streams the chat response 
def stream_chat(history):
    stream = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=history,
        tools=TOOLS,
        stream=True,
    )

    calls = {}
    full_response = ""
    agent_label_printed = False
    thinking_label_printed = False

    try:
        for event in stream:
            if not event.choices:
                continue
            delta = event.choices[0].delta

            # 1. Show thinking
            reasoning = getattr(delta, "reasoning", None) or getattr(
                delta, "reasoning_content", None
            )
            if reasoning:
                if not thinking_label_printed:
                    log_thinking("thinking: ")
                    thinking_label_printed = True
                log_thinking(reasoning)

            # 2. Handle streaming the assistant's message content
            if delta.content:
                if not agent_label_printed:
                    print("🤖 Assistant: ", end="", flush=True)
                    agent_label_printed = True
                print(delta.content, end="", flush=True)
                full_response += delta.content

            # 3. Tool calls
            for tc in delta.tool_calls or []:
                obj = calls.setdefault(
                    tc.index,
                    SimpleNamespace(
                        id=None, function=SimpleNamespace(name="", arguments="")
                    ),
                )
                if tc.id:
                    obj.id = tc.id
                if tc.function and tc.function.name:
                    obj.function.name += tc.function.name
                if tc.function and tc.function.arguments:
                    obj.function.arguments += tc.function.arguments
    except KeyboardInterrupt:
        print("\nStopped by user.")
        calls = {}  # Clear calls if interrupted

    if agent_label_printed:
        print()  # Print a newline after the assistant's message

    calls_list = []
    for key in sorted(calls):
        calls_list.append(calls[key])

    return full_response, calls_list


# Builds a payload for tool calls to be saved in the chat history
def build_tool_call_payload(tool_calls):
    payload = []
    for tool_call in tool_calls:
        tool_call_dict = {
            "id": tool_call.id,
            "type": "function",
            "function": {
                "name": tool_call.function.name,
                "arguments": tool_call.function.arguments,
            },
        }
        payload.append(tool_call_dict)
    return payload


# Prints the saved chats in a user-friendly format
def show_chats(chats):
    print("\nSaved Chats:")
    chat_number = 1 

    for chat in chats:
        title = chat["title"]
        count = chat["count"]
        updated = chat["updated"]

        print(f"{chat_number}. {title} - {count} messages: (Last updated: {updated})")
        chat_number += 1


# Handles '/' commands
def handle_command(command):
    global messages, chat_file_path
    
    if command == "/new":
        messages = []
        chat_file_path = None
        append_message(messages, "system", SYSTEM_PROMPT)
        print("Started a new chat. The old is still saved in the chat history.")
        return True

    if command == "/chats":
        existing_chats = list_chats()
        if existing_chats:
            show_chats(existing_chats)
        else:
            print("No saved chats found.")
        return True

    if command == "/resume":
        existing_chats = list_chats()

        if not existing_chats:
            print("No saved chats found.")
            return True

        show_chats(existing_chats)
        choice = input("Enter the chat number to resume (Press Enter to cancel): ")
        choice = choice.strip() 

        if not choice:
            return True

        if not choice.isdigit() or not (1 <= int(choice) <= len(existing_chats)):
            print("Invalid choice.")
            return True

        picked_chat = existing_chats[int(choice)-1]
        data = load_chat(picked_chat["path"])

        if data is None:
            print("Failed to load the selected chat.")
            return True


        messages = []
        append_message(messages, "system", SYSTEM_PROMPT)
        messages.extend(data["messages"])
        print(messages)

        chat_file_path = picked_chat["path"]
        print(f"Resumed: {picked_chat['title']} ({len(data['messages'])} messages)")
        return True

    if command == "/deletefact":
        facts = long_term_memory.get_facts()
        if not facts:
            print("No facts found in long-term memory.")
            return True

        choice = input("Enter the fact number to delete (Press Enter to cancel): ")
        choice = choice.strip()

        if not choice:
            return True

        if not choice.isdigit() or not (1 <= int(choice) <= len(facts)):
            print("Invalid choice.")
            return True

        fact_id = facts[int(choice)-1][0] # the first element of the tuple is the fact ID
        long_term_memory.delete_fact(fact_id)
        print(f"Deleted fact number {choice}.")
        return True

    if command == "/facts":
        facts = long_term_memory.get_facts()
        if not facts:
            print("No facts found in long-term memory.")
            return True

        print("\nFacts in long-term memory:")
        index = 1 
        for fact_id, fact in facts:
            print(f"{index}. {fact}")
            index += 1
        return True


    if command == "/help":
        print("\nAvailable commands:")
        print("/new - Start a new chat")
        print("/chats - List saved chats")
        print("/resume - Resume a saved chat")
        print("/help - Show this help message")
        print("/facts - List facts in long-term memory")
        print("/deletefact - Delete a fact from long-term memory")
        print("exit, quit, q, bye - Exit the assistant\n")
        return True

    return False  # Command not recognized


# Handles resuming the last chat if available
def handle_existing_chat():
    global chat_file_path, messages
    existing_chats = list_chats()  # load all existing chats from the CHAT_FOLDER

    if existing_chats:
        last_chat = existing_chats[0]
        answer = input(f"Continue your last chat \"{last_chat['title']}\"? (y/n): ")

        if answer.lower() == "y":
            data = load_chat(last_chat["path"])
            if data is not None:
                messages = []
                append_message(messages, "system", SYSTEM_PROMPT)
                messages.extend(data["messages"])
                chat_file_path = last_chat["path"]
                print(f"Resumed: {last_chat['title']} ({len(data['messages'])} messages)")
 
facts = long_term_memory.get_facts()
if facts:
    lines = "\n".join(f" - {fact}" for fact in facts)
    SYSTEM_PROMPT += f"\n\nKnown facts about the user:\n{lines}"

append_message(messages, "system", SYSTEM_PROMPT)
handle_existing_chat()

while True:
    user_input = input("\n🥸  Rick: ")

    if user_input.lower() in ["exit", "quit", "q", "bye"]:
        break

    # handle user commands like /new, /chats, resume or /NEW /CHATS /RESUME
    command = user_input.strip().lower()

    if command.startswith("/"):
        if handle_command(command):
            continue  # Command was handled, skip the rest of the loop
        else: 
            print("Unknown command. Type /help for a list of commands.")
            continue


    append_message(messages, "user", user_input)

    for step in range(MAX_STEPS):
        full_response, tool_calls = stream_chat(messages)
        if not tool_calls:  # there are no tool calls to be made
            break

        log(f"Step {step + 1}: model requested {len(tool_calls)} tool call(s).")
        messages.append(
            {
                "role": "assistant",
                "content": full_response,
                "tool_calls": build_tool_call_payload(tool_calls),
            }
        )

        for tool_call in tool_calls:
            result = run_tool(tool_call)
            append_message(messages, "tool", result, tool_call.id)
    else:
        fallback = "Sorry, I could not finish this within the step limit"
        append_message(messages, "assistant", fallback)

        chat_file_path = save_chat(messages[1:], chat_file_path)
        print(f"🤖 Assistant: {fallback}")
        continue  # Skip saving the chat again since we already did it


    append_message(messages, "assistant", full_response)
    chat_file_path = save_chat(messages[1:], chat_file_path)
