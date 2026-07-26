"""Persistent Memory Agent — Agno + Nebius AI Studio.

Demonstrates an AI agent that remembers who you are across conversations and
across process restarts, using Agno's v2 memory system backed by SQLite.

Two modes:
    uv run main.py           # scripted three-step demo
    uv run main.py --chat    # interactive REPL against the same memory store
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.pretty import pprint
from rich.rule import Rule

from agno.agent import Agent
from agno.memory.v2.db.sqlite import SqliteMemoryDb
from agno.memory.v2.memory import Memory
from agno.models.nebius import Nebius
from agno.storage.sqlite import SqliteStorage

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #

MODEL_ID = "deepseek-ai/DeepSeek-V3-0324"
DB_FILE = "tmp/agent.db"
MEMORY_TABLE = "user_memories"
SESSION_TABLE = "agent_sessions"
NUM_HISTORY_RUNS = 3

# The three-step conversation from the README walkthrough.
DEMO_CONVERSATION = [
    ("Introduction", "My name is Arindam and I support Mohun Bagan."),
    ("Location Query", "I live in Kolkata, where should i move within a 4 hour drive?"),
    ("Memory Recall", "Tell me about Arindam"),
]

console = Console()


def load_api_key() -> str:
    """Read NEBIUS_API_KEY from the environment, failing with a clear message."""
    load_dotenv()
    api_key = os.getenv("NEBIUS_API_KEY", "").strip()
    if not api_key:
        console.print(
            Panel(
                "[bold red]NEBIUS_API_KEY is not set.[/bold red]\n\n"
                "Create a [cyan].env[/cyan] file next to [cyan]main.py[/cyan] containing:\n\n"
                '  [green]NEBIUS_API_KEY=your_nebius_api_key_here[/green]\n\n'
                "Grab a key from [link=https://studio.nebius.ai/]https://studio.nebius.ai/[/link].",
                title="Missing credentials",
                border_style="red",
            )
        )
        sys.exit(1)
    return api_key


def build_agent(user_id: str) -> tuple[Agent, Memory]:
    """Wire up the memory store, the session store, and the agent that uses them."""
    Path(DB_FILE).parent.mkdir(parents=True, exist_ok=True)

    # Long-term memory: the model distils durable facts out of the conversation
    # and persists them as rows in `user_memories`, keyed by user_id.
    memory = Memory(
        model=Nebius(id=MODEL_ID),
        db=SqliteMemoryDb(table_name=MEMORY_TABLE, db_file=DB_FILE),
    )

    # Short-term memory: full transcripts of every run, stored in `agent_sessions`.
    storage = SqliteStorage(table_name=SESSION_TABLE, db_file=DB_FILE)

    agent = Agent(
        model=Nebius(id=MODEL_ID),
        user_id=user_id,
        memory=memory,
        storage=storage,
        # Let the agent decide when to create, update, or delete memories.
        enable_agentic_memory=True,
        # Extract user memories automatically after every run.
        enable_user_memories=True,
        # Replay the last N runs into the prompt so follow-ups have context.
        add_history_to_messages=True,
        num_history_runs=NUM_HISTORY_RUNS,
        markdown=True,
    )
    return agent, memory


def show_memories(memory: Memory, user_id: str) -> None:
    """Print everything the agent currently believes about this user."""
    console.print(Rule(f"[bold cyan]Memories about {user_id}[/bold cyan]"))
    memories = memory.get_user_memories(user_id=user_id)
    if not memories:
        console.print("[dim]No memories stored yet.[/dim]")
        return
    pprint(memories)


def run_demo(agent: Agent, memory: Memory, user_id: str) -> None:
    """Walk through the scripted conversation, showing memory growth after each turn."""
    for step, (label, prompt) in enumerate(DEMO_CONVERSATION, start=1):
        console.print(Rule(f"[bold magenta]Step {step} — {label}[/bold magenta]"))
        console.print(f"[bold green]User:[/bold green] {prompt}\n")
        agent.print_response(
            prompt,
            stream=True,
            user_id=user_id,
            stream_intermediate_steps=True,
        )
        show_memories(memory, user_id)


def run_chat(agent: Agent, memory: Memory, user_id: str) -> None:
    """Interactive REPL. Type `/memories` to inspect the store, `/exit` to quit."""
    console.print(
        Panel(
            f"Chatting as [bold cyan]{user_id}[/bold cyan]. "
            "Type [green]/memories[/green] to inspect stored memories, "
            "[green]/exit[/green] to quit.",
            title="Interactive mode",
            border_style="cyan",
        )
    )
    while True:
        try:
            prompt = console.input("\n[bold green]You:[/bold green] ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[dim]Bye.[/dim]")
            return

        if not prompt:
            continue
        if prompt in {"/exit", "/quit"}:
            console.print("[dim]Bye.[/dim]")
            return
        if prompt == "/memories":
            show_memories(memory, user_id)
            continue

        agent.print_response(
            prompt,
            stream=True,
            user_id=user_id,
            stream_intermediate_steps=True,
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--user-id",
        default=os.getenv("AGENT_USER_ID", "ava"),
        help="Identifier used to isolate memories between users (default: ava).",
    )
    parser.add_argument(
        "--chat",
        action="store_true",
        help="Start an interactive session instead of the scripted demo.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    load_api_key()

    console.print(
        Panel(
            f"Model: [cyan]{MODEL_ID}[/cyan] via Nebius AI Studio\n"
            f"Database: [cyan]{DB_FILE}[/cyan]\n"
            f"User ID: [cyan]{args.user_id}[/cyan]",
            title="Persistent Memory Agent",
            border_style="magenta",
        )
    )

    agent, memory = build_agent(args.user_id)

    if args.chat:
        run_chat(agent, memory, args.user_id)
    else:
        run_demo(agent, memory, args.user_id)
        console.print(
            "\n[dim]Run again — the agent still remembers. "
            "Memories live in "
            f"{DB_FILE}.[/dim]"
        )


if __name__ == "__main__":
    main()
