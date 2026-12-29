from langchain_core.messages import AIMessage, HumanMessage
from test_agent import FakeToolModel, ask

from langchain_agent.agent import build_agent


def test_thread_memory_and_isolation() -> None:
    script = [
        AIMessage(content="Hello Nila"),
        AIMessage(content="Hello Alex"),
        AIMessage(content="Welcome back"),
    ]

    agent = build_agent(model=FakeToolModel(messages=iter(script)))

    ask(agent, "My name is Nila", "a")
    result_b = ask(agent, "My name is Alex", "b")
    result_a = ask(agent, "What is my name?", "a")

    messages_a = [
        message.content for message in result_a["messages"] if isinstance(message, HumanMessage)
    ]

    messages_b = [
        message.content for message in result_b["messages"] if isinstance(message, HumanMessage)
    ]

    assert messages_a == [
        "My name is Nila",
        "What is my name?",
    ]

    assert messages_b == ["My name is Alex"]

    assert len(result_a["messages"]) == 4
    assert len(result_b["messages"]) == 2
