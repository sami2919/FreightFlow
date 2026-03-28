"""Text-mode CLI for testing agents without voice."""
from __future__ import annotations

import asyncio
import sys

from langchain_core.messages import HumanMessage

from .graph import build_graph, initial_state


async def run_cli(agent_type: str = "sales") -> None:
    graph = build_graph()
    state = initial_state(agent_type=agent_type)

    print(f"\n{'='*60}")
    print(f"FreightFlow CLI — {agent_type.replace('_', ' ').title()} Agent")
    print(f"Call ID: {state['call_id']}")
    print(f"{'='*60}")
    print("Type your messages. Type 'quit' to end the call.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if user_input.lower() in ("quit", "exit", "q"):
            break

        state["messages"] = list(state["messages"]) + [HumanMessage(content=user_input)]

        result = await graph.ainvoke(state)
        state = result

        # Print the last AI message
        for msg in reversed(state["messages"]):
            if msg.type == "ai" and msg.content:
                print(f"\nAgent: {msg.content}\n")
                break

        if state.get("classification"):
            print(f"\n--- Call classified: {state['classification']} ---")
            print(f"--- Sentiment: {state['sentiment']} ---")
            break


if __name__ == "__main__":
    agent = sys.argv[1] if len(sys.argv) > 1 else "sales"
    asyncio.run(run_cli(agent))
