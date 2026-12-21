import os
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

CHAT_FOLDER = os.getenv("CHAT_FOLDER")

# List saved chats, most recently used first
def list_chats():
    if not os.path.exists(CHAT_FOLDER):
        return []

    chats = []
    for filename in os.listdir(CHAT_FOLDER):
        if not filename.endswith(".json"):
            continue

        file_path = os.path.join(CHAT_FOLDER, filename)
        data = load_chat(file_path)
        if data is None:
            print(f"Skipped unreadable file : {filename}.")
            continue

        chats.append({
            "path": file_path,
            "title": data.get("title", "(untitled)"),
            "updated": data.get("updated", ""),
            "count": len(data["messages"])
        })

    chats.sort(key=lambda c: c["updated"], reverse=True)
    return chats


# Saves the chat to a JSON file. Returns the path of the saved file.
# path=None means brand new chat
def save_chat(messsages, path):
    os.makedirs(CHAT_FOLDER, exist_ok=True)

    if path is None:
        filename = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        path = os.path.join(CHAT_FOLDER, f"{filename}.json")


    data = {
        "title": messsages[0]["content"][:40],
        "updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "messages": messsages
    }

    # Write to a temporary file first, then rename it to avoid data loss
    tmp_file = path + ".tmp"
    with open(tmp_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    os.replace(tmp_file, path)

    return path


# Load one chat. Returns None if the file is missing, broken or not a chat
def load_chat(path):
    with open(path, "r", encoding="utf-8") as f:
        chat_data = json.load(f)
    return chat_data
