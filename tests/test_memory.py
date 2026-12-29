from langchain_core.messages import AIMessage
from test_agent import FakeToolModel, ask

from langchain_agent.agent import build_agent


def test_thread_memory_and_isolation() -> None:
    script = [AIMessage(content=text) for text in ("one", "two", "three")]
    agent = build_agent(model=FakeToolModel(messages=iter(script)))
    ask(agent, "first", "a")
    assert len(ask(agent, "follow-up", "a")["messages"]) == 4
    assert len(ask(agent, "new chat", "b")["messages"]) == 2
