"""Tiny CLI: uv run python -m langchain_agent.main"""

from typing import Any

from langchain_core.messages import BaseMessage
from langgraph.errors import GraphRecursionError

from langchain_agent.agent import build_agent
from langchain_agent.config import load_settings


def print_trace(messages: list[BaseMessage]) -> None:
    """Print tool calls and observations with correlation IDs."""
    for message in messages:
        for call in getattr(message, "tool_calls", []):
            call_id = call.get("id")

            print(f"  action: {call['name']} {call['args']}")
            print(f"  call_id: {call_id}")

        if message.type == "tool":
            tool_call_id = getattr(message, "tool_call_id", None)

            print(f"  observation: {message.content}")
            print(f"  tool_call_id: {tool_call_id}")


def main() -> None:
    settings = load_settings()
    agent = build_agent()
    cfg: Any = {
        "configurable": {"thread_id": "demo"},
        "recursion_limit": settings.max_steps * 2,
    }
    seen = 0
    while (text := input("you> ").strip()) not in {"", "exit"}:
        try:
            out = agent.invoke({"messages": [{"role": "user", "content": text}]}, cfg)
        except GraphRecursionError:
            print("Stopped: step limit reached.")
            continue
        messages = out["messages"]
        print_trace(messages[seen:])
        seen = len(messages)
        print(messages[-1].content)


if __name__ == "__main__":
    main()
