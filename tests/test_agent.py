from collections.abc import Sequence
from typing import Any

import pytest
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage, ToolMessage
from langgraph.errors import GraphRecursionError

from langchain_agent.agent import build_agent


class FakeToolModel(GenericFakeChatModel):
    """Scripted model that accepts bind_tools, so no Ollama is needed."""

    def bind_tools(self, tools: Sequence[Any], **kwargs: Any) -> "FakeToolModel":
        return self


def call(name: str, args: dict[str, str], call_id: str) -> AIMessage:
    return AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": call_id}])


def ask(agent: Any, text: str, thread: str, limit: int = 16) -> dict[str, Any]:
    config = {"configurable": {"thread_id": thread}, "recursion_limit": limit}
    return agent.invoke({"messages": [{"role": "user", "content": text}]}, config)


def test_multi_tool_scenario() -> None:
    script = [
        call("search", {"query": "height of eiffel tower"}, "1"),
        call("calculator", {"expression": "330*2"}, "2"),
        AIMessage(content="660 meters"),
    ]
    agent = build_agent(model=FakeToolModel(messages=iter(script)))
    out = ask(agent, "What is twice the height of the Eiffel Tower?", "a")
    observations = [m.content for m in out["messages"] if isinstance(m, ToolMessage)]
    assert "330" in observations[0]
    assert observations[1] == "660"
    assert out["messages"][-1].content == "660 meters"


def test_step_limit() -> None:
    script = [call("search", {"query": "x"}, str(i)) for i in range(10)]
    agent = build_agent(model=FakeToolModel(messages=iter(script)))
    with pytest.raises(GraphRecursionError):
        ask(agent, "loop", "b", limit=4)
