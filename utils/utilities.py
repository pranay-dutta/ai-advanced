import os

START_SEQUENCE = "\033[90m"  # ANSI escape code for gray text
END_SEQUENCE = "\033[0m"  # ANSI escape code to reset text color


def log(text: str):
    if os.getenv("DEBUG") == "True":
        print(f"{START_SEQUENCE}   {text}{END_SEQUENCE}")


def log_thinking(text: str):
    if os.getenv("LOG_THINKING") == "True":
        print(f"{START_SEQUENCE}{text}{END_SEQUENCE}", end="", flush=True)


def append_message(messages: list, role: str, content: str, tool_id: str = None):
    if tool_id:
        messages.append({"role": role, "content": content, "tool_call_id": tool_id})
    else:
        messages.append({"role": role, "content": content})
