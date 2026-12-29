from pathlib import Path

import pytest

from langchain_agent import tool_logic
from langchain_agent.tools import calculator, file_lookup, search


def test_calculate_ok() -> None:
    assert tool_logic.calculate("330*2") == "660"


@pytest.mark.parametrize("expr", ["__import__('os')", "2**10000", "a+1", "5%2"])
def test_calculate_rejects_unsupported(expr: str) -> None:
    with pytest.raises(ValueError):
        tool_logic.calculate(expr)


def test_calculator_tool_handles_div_zero() -> None:
    assert calculator.invoke({"expression": "1/0"}).startswith("Error")


def test_search_finds_eiffel_height() -> None:
    assert "330" in search.invoke({"query": "height of Eiffel Tower"})


def test_read_file_blocks_traversal(tmp_path: Path) -> None:
    assert tool_logic.read_file("../x.txt", tmp_path).startswith("Error")


def test_file_lookup_reads_file() -> None:
    assert "langchain-agent-rebuild" in file_lookup.invoke({"filename": "sample.txt"})
