<div align="center">

# 🧠 Persistent Memory Agent

### An AI agent that actually remembers you — across turns, across sessions, across restarts.

Built with the [**Agno**](https://github.com/agno-agi/agno) agent framework and [**Nebius AI Studio**](https://studio.nebius.ai/) models.

[![Live Demo](https://img.shields.io/badge/Live_Demo-Visit_Site-6366f1?style=for-the-badge&logo=github)](https://tirth1263.github.io/persistent-memory-agent-agno/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Agno](https://img.shields.io/badge/Agno-1.8-00C2A8?style=for-the-badge)](https://github.com/agno-agi/agno)
[![Nebius](https://img.shields.io/badge/Nebius-DeepSeek--V3-1a1a2e?style=for-the-badge)](https://studio.nebius.ai/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

</div>

---

## 🤔 The Problem

Every LLM is an amnesiac. You tell it your name, close the terminal, and it's a stranger again. The usual workaround — stuffing the entire chat log into the next prompt — collapses the moment the conversation outgrows the context window, and it burns tokens replaying trivia the model doesn't need.

**Memory is not history.** History is *what was said*. Memory is *what mattered*.

This project demonstrates the difference: an agent that reads a conversation, decides which facts about you are worth keeping, writes them to a database, and pulls them back on demand — even after the process has exited.

---

## ✨ What Makes This Different

| | |
|---|---|
| 🗄️ **Persistent Memory** | Facts survive process restarts. SQLite on disk, not a Python dict. |
| 🤖 **Agentic Memory** | The agent *decides* what to remember, update, or forget — no manual `memory.add()` calls. |
| 👤 **User Memories** | Salient facts are extracted automatically after every single run. |
| 💬 **Chat History** | Full transcripts stored per session; the last N runs replay into context. |
| ⚡ **Streaming Responses** | Tokens stream live, and intermediate reasoning steps are visible as they happen. |
| 🎨 **Rich Output** | Panels, rules, and pretty-printed memory dumps via the `rich` library. |
| 🔐 **Memory Isolation** | Every memory row is keyed by `user_id`. Two users, two disjoint worlds. |

---

## 🎬 See It In Action

The scripted demo walks through a three-step conversation and prints the memory store after each turn, so you can watch memories *accumulate in real time*.

### Step 1 — Introduction
```
User: My name is Arindam and I support Mohun Bagan.
```
The agent replies conversationally, then quietly extracts two durable facts.

```
──────────────────── Memories about ava ────────────────────
[ UserMemory(memory='User's name is Arindam.',       topics=['name']),
  UserMemory(memory='User supports Mohun Bagan.',    topics=['sports', 'preferences']) ]
```

### Step 2 — Location Query
```
User: I live in Kolkata, where should i move within a 4 hour drive?
```
A new fact lands (`lives in Kolkata`) — and notice the recommendations lean toward places a Mohun Bagan supporter would care about. **The agent is reasoning over memory, not just storing it.**

### Step 3 — Memory Recall
```
User: Tell me about Arindam
```
No name was mentioned in this session's context window. The agent retrieves from the database and answers anyway.

> 💡 **The real test:** kill the process. Run `uv run main.py` again. It still knows.

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                          main.py                             │
└───────────────────────────┬──────────────────────────────────┘
                            │
                ┌───────────▼────────────┐
                │      Agno Agent        │
                │                        │
                │  enable_agentic_memory │
                │  enable_user_memories  │
                │  add_history_to_msgs   │
                │  num_history_runs = 3  │
                └─────┬────────────┬─────┘
                      │            │
        ┌─────────────▼──┐      ┌──▼──────────────┐
        │  Memory (v2)   │      │  SqliteStorage  │
        │  long-term     │      │  short-term     │
        │                │      │                 │
        │ + Nebius model │      │ full transcripts│
        │   to distil    │      │  per session    │
        │   facts        │      │                 │
        └────────┬───────┘      └────────┬────────┘
                 │                       │
                 └──────────┬────────────┘
                            │
                  ┌─────────▼──────────┐
                  │   tmp/agent.db     │
                  │                    │
                  │  • user_memories   │
                  │  • agent_sessions  │
                  └────────────────────┘
```

### The Two Memory Systems

Agno separates memory into two layers, and understanding the split is the whole point of this project:

**1. `Memory` (long-term, `agno.memory.v2`)**
A Nebius-backed model reads each exchange and distils it into atomic, durable facts — *"User's name is Arindam"* — written to the `user_memories` table and keyed by `user_id`. It's model-driven, which is why it captures the *meaning* rather than the raw text.

**2. `SqliteStorage` (short-term)**
Every run is written verbatim to `agent_sessions`. With `add_history_to_messages=True` and `num_history_runs=3`, the last three exchanges are replayed into the prompt so follow-up questions ("what about the second one?") resolve naturally — bounded, so context never blows up.

Long-term memory is *lossy and permanent*. Short-term memory is *lossless and bounded*. You need both.

---

## 🛠️ Prerequisites

- **Python 3.11+**
- **[uv](https://docs.astral.sh/uv/)** — fast Python package manager
- **A Nebius API key** — free tier available at [studio.nebius.ai](https://studio.nebius.ai/)

---

## 📦 Installation

**1. Clone the repository and navigate to the project directory:**

```bash
git clone https://github.com/tirth1263/persistent-memory-agent-agno.git
cd persistent-memory-agent-agno
```

**2. Install dependencies:**

```bash
uv sync
```

**3. Set up your environment variables:**

```bash
# Create a .env file
echo "NEBIUS_API_KEY=your_nebius_api_key_here" > .env
```

Or copy the template and fill it in:

```bash
cp .env.example .env
```

---

## 🚀 Usage

**Run the scripted three-step demo:**

```bash
uv run main.py
```

**Or start an interactive chat against the same memory store:**

```bash
uv run main.py --chat
```

Inside the chat, `/memories` dumps everything the agent currently knows about you and `/exit` quits.

**Talk to it as a different person** — memories stay completely isolated:

```bash
uv run main.py --chat --user-id tirth
```

### What the Demo Does

The application demonstrates a three-step conversation flow:

1. **Introduction** — the user introduces themselves (*"My name is Arindam and I support Mohun Bagan."*)
2. **Location Query** — the user asks for recommendations based on their location (*"I live in Kolkata, where should i move within a 4 hour drive?"*)
3. **Memory Recall** — the user asks the agent to recall information about them (*"Tell me about Arindam"*)

After each interaction, the application displays the current memories stored about the user.

---

## 🔧 Configuration

All configuration lives at the top of [`main.py`](main.py) as plain constants — no config framework to learn:

| Setting | Default | What it controls |
|---|---|---|
| `MODEL_ID` | `deepseek-ai/DeepSeek-V3-0324` | Nebius model used for both chat and memory extraction |
| `DB_FILE` | `tmp/agent.db` | SQLite file holding both tables |
| `MEMORY_TABLE` | `user_memories` | Long-term memory table name |
| `SESSION_TABLE` | `agent_sessions` | Chat history table name |
| `NUM_HISTORY_RUNS` | `3` | How many previous runs get replayed into context |
| `--user-id` | `ava` | Identity used to isolate memories (also reads `AGENT_USER_ID`) |

---

## 📊 Database Schema

A single SQLite file, two tables:

**`user_memories`** — extracted long-term facts

| Column | Purpose |
|---|---|
| `id` | Unique memory identifier |
| `user_id` | Owner of the memory — the isolation key |
| `memory` | The distilled fact, as JSON (text + topics) |
| `created_at` / `updated_at` | Timestamps, so you can watch memories evolve |

**`agent_sessions`** — full conversation history

| Column | Purpose |
|---|---|
| `session_id` | Unique session identifier |
| `user_id` | Who the session belongs to |
| `memory` | Serialized runs — every message, every tool call |
| `session_data` / `agent_data` | Agent configuration and session metadata |
| `created_at` / `updated_at` | Timestamps |

Both are created automatically on first run. Inspect them with any SQLite browser:

```bash
sqlite3 tmp/agent.db "SELECT user_id, memory FROM user_memories;"
```

---

## 🔍 Example Output

Running the demo shows:

- **Streaming agent responses** — tokens appear as they're generated
- **Intermediate processing steps** — memory-update tool calls surfaced live
- **Current memories** about the user after each interaction
- **How memories evolve** and accumulate over time

---

## 🎨 Customization

Easy places to make this your own:

- **Change the user** — pass `--user-id <name>` and watch a completely separate memory world
- **Swap the model** — any Nebius model ID works; try Llama or Qwen variants
- **Move the database** — point `DB_FILE` at a shared path to sync memory across machines
- **Tune the context window** — raise `NUM_HISTORY_RUNS` for longer conversational recall, lower it to cut tokens
- **Write your own script** — edit `DEMO_CONVERSATION` in [`main.py`](main.py) to demo your own scenario
- **Give the agent tools** — Agno agents accept a `tools=[...]` list; memory composes with web search, calculators, and anything else

---

## 📁 Project Structure

```
persistent-memory-agent-agno/
├── main.py            # The agent, the demo, the interactive REPL
├── pyproject.toml     # Dependencies and project metadata
├── .env.example       # Environment variable template
├── docs/
│   └── index.html     # The project website (GitHub Pages)
├── LICENSE
└── README.md
```

---

## 🧯 Troubleshooting

**`NEBIUS_API_KEY is not set`**
The `.env` file must sit next to `main.py`. Check with `cat .env` — no quotes needed around the key.

**The agent doesn't remember anything**
Confirm `tmp/agent.db` exists and has rows. If you changed `--user-id` between runs, you're talking to a different identity with a different memory store.

**Memories look duplicated**
That's agentic memory working through an ambiguity — the model chose to add rather than update. Ask the agent directly ("forget that I support Mohun Bagan") and it will clean up after itself.

---

## 🤝 Contributing

Contributions are welcome. Good places to start:

- Adding new conversation examples
- Implementing additional memory features (semantic search, memory summarisation, TTL/expiry)
- Improving the documentation
- Adding error handling and validation
- Swapping SQLite for Postgres or a vector store

Open an issue or send a pull request.

---

## 📄 License

Released under the [MIT License](LICENSE).

---

## 🙏 Acknowledgements

- [**Agno**](https://github.com/agno-agi/agno) — the agent framework doing the heavy lifting
- [**Nebius AI Studio**](https://studio.nebius.ai/) — fast, affordable inference
- [**DeepSeek-V3**](https://www.deepseek.com/) — the model behind both the conversation and the memory extraction
- [**Rich**](https://github.com/Textualize/rich) — for making terminal output worth looking at
- Inspired by the memory agent example in [awesome-ai-apps](https://github.com/Arindam200/awesome-ai-apps)

---

<div align="center">

**If this helped you understand agent memory, consider leaving a ⭐**

[🌐 Live Site](https://tirth1263.github.io/persistent-memory-agent-agno/) · [🐛 Report a Bug](https://github.com/tirth1263/persistent-memory-agent-agno/issues) · [💡 Request a Feature](https://github.com/tirth1263/persistent-memory-agent-agno/issues)

</div>
