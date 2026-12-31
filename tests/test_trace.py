import pytest
from langchain_core.messages import AIMessage, ToolMessage

from langchain_agent.main import print_trace


def test_trace_includes_tool_call_ids(
    capsys: pytest.CaptureFixture[str],
) -> None:
    ai_message = AIMessage(
        content="",
        tool_calls=[
            {
                "name": "calculator",
                "args": {"expression": "2+3"},
                "id": "call-123",
            }
        ],
    )

    tool_message = ToolMessage(
        content="5",
        tool_call_id="call-123",
    )

    print_trace([ai_message, tool_message])

    output = capsys.readouterr().out

    assert "action: calculator" in output
    assert "  call_id: call-123" in output
    assert "observation: 5" in output
    assert "tool_call_id: call-123" in output
