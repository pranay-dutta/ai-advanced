# AI Advanced

A command-line AI assistant built with Python and the OpenAI-compatible API
(local [Ollama](https://ollama.com)). It streams responses, supports tool
calling, remembers conversations, and answers company questions using a local
RAG (Retrieval-Augmented Generation) knowledge base.

## About the Project

The assistant acts as a helper for **Zorvex Technologies** employees:

- Streams answers token by token, including the model's "thinking" output.
- Calls tools automatically when needed (time, weather, user city).
- Searches a local knowledge base (leave, HR, medical, hiring, tech, RCA,
  travel expenses) and answers **only** from the retrieved text, citing the
  source, e.g. `(leave_policy.txt #3)`.
- Saves every chat to disk and lets you resume previous conversations.
- Runs fully locally against Ollama — no cloud API key required.

### How it works

1. Your message is sent to the model with a system prompt and a list of tools.
2. If the model requests a tool, the tool runs and its result is fed back.
3. The loop repeats (max 5 steps) until the model produces a final answer.
4. The conversation is saved as JSON in `chat_history/`.

## Project Structure

```
.
├── simple_ai_assistant.py   # Entry point: chat loop, streaming, commands
├── tools.py                 # Tool definitions and dispatch (time, weather, KB search)
├── system_prompt.py         # Assistant persona and instructions
├── memory.py                # Save, load and list chat history
├── utils/
│   └── utilities.py         # Logging and message helpers
├── snippets/                # Standalone experiments (RAG, embeddings, streaming)
│   └── rag.py               # Knowledge base chunking, embeddings and search
├── knowledge_base/          # Company documents (.txt) + vector store
├── chat_history/            # Saved conversations (generated at runtime)
├── .env.example             # Configuration template
└── run.sh                   # Convenience launcher
```

## Requirements

- Python 3.10+ (tested with 3.12)
- [Ollama](https://ollama.com) running locally
- Two Ollama models:
  - a chat model, e.g. `qwen3:1.7b`
  - an embedding model, e.g. `nomic-embed-text`

Pull them once:

```bash
ollama pull qwen3:1.7b
ollama pull nomic-embed-text
```

## Clone the Project

```bash
git clone https://github.com/<your-username>/ai-advanced.git
cd ai-advanced
```

> Replace `<your-username>` with the actual repository owner.

## Setup

1. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   ```

2. Install dependencies:

   ```bash
   pip install openai python-dotenv requests numpy
   ```

   Optional (only for the experiments in `snippets/`):

   ```bash
   pip install chromadb
   ```

3. Create your environment file:

   ```bash
   cp .env.example .env
   ```

4. Edit `.env` if needed (defaults work with a local Ollama install):

   | Variable            | Description                                      | Default                          |
   | ------------------- | ------------------------------------------------ | -------------------------------- |
   | `BASE_URL`          | OpenAI-compatible endpoint                       | `http://localhost:11434/v1`      |
   | `MODEL`             | Chat model name                                  | `qwen3:1.7b`                     |
   | `API_KEY`           | API key (any value for local Ollama)             | `dummy_key`                      |
   | `DEBUG`             | Show tool-call and debug logs (`True`/`False`)   | `True`                           |
   | `LOG_THINKING`      | Stream the model's reasoning (`True`/`False`)    | `True`                           |
   | `EMBEDDING_MODEL`   | Model used for embeddings                        | `nomic-embed-text:latest`        |
   | `KB_FOLDER`         | Folder with knowledge base `.txt` files          | `knowledge_base`                 |
   | `VECTOR_STORE_FILE` | Cached embeddings file                           | `knowledge_base/vector_store.json` |
   | `CHAT_FOLDER`       | Folder for saved chats                           | `chat_history`                   |

   > On first run, if `knowledge_base/vector_store.json` is missing, the
   > assistant chunks the documents, embeds them and builds the file
   > automatically.

## Run

```bash
./run.sh
```

or directly:

```bash
python3 simple_ai_assistant.py
```

If a previous chat exists, you will be asked whether to continue it.

### Chat Commands

| Command   | Action                                  |
| --------- | --------------------------------------- |
| `/new`    | Start a new chat (old one stays saved)  |
| `/chats`  | List saved chats                        |
| `/resume` | Pick a saved chat to continue           |
| `exit` / `quit` / `q` / `bye` | Quit the assistant |

### Example prompts

```
What is the leave policy for new employees?
What's the weather in Mumbai?
What time is it?
```

## Available Tools

| Tool                  | Purpose                                             |
| --------------------- | --------------------------------------------------- |
| `get_current_time`    | Current date/time (Asia/Kolkata)                    |
| `get_current_weather` | Live weather for a city (via `wttr.in`)             |
| `get_user_city`       | Returns the user's home city                        |
| `search_knowledge_base` | Semantic search over `knowledge_base/*.txt` (top 2) |

## Knowledge Base

Place company documents as `.txt` files in `knowledge_base/`. Chunks are split
on blank lines. If you edit or add documents, delete
`knowledge_base/vector_store.json` so it is rebuilt on the next start.

Included documents: `leave_policy.txt`, `medical_policy.txt`, `hr_docs.txt`,
`hiring_process.txt`, `tech_docs.txt`, `rca_docs.txt`, `travel_expense.txt`.

## Troubleshooting

- **Connection error** — make sure Ollama is running (`ollama serve`) and
  `BASE_URL` matches its address.
- **Model not found** — pull it with `ollama pull <model>` and set `MODEL` in
  `.env` accordingly.
- **Slow first response** — the embedding model loads and the vector store may
  need to be built on first use.
- **Answers missing from the knowledge base** — delete
  `knowledge_base/vector_store.json` and restart to re-index.

## Notes

- `snippets/` contains standalone learning experiments (embedding tests,
  chunk/semantic search, ChromaDB, streaming). They are not used by the main
  assistant and can be run individually, e.g. `python3 snippets/rag.py`.
- `chat_history/` is generated at runtime and is git-ignored.
- `.env` contains local settings and is git-ignored; commit only
  `.env.example`.
