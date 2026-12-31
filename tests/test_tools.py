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


def test_calculator_preserves_large_integer_precision() -> None:
    assert tool_logic.calculate("9007199254740992+1") == "9007199254740993"


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("7/2", "3.5"),
        ("-10+3", "-7"),
        ("2**10", "1024"),
        ("(2+3)*4", "20"),
    ],
)
def test_calculator_valid_operations(
    expression: str,
    expected: str,
) -> None:
    assert tool_logic.calculate(expression) == expected


@pytest.mark.parametrize(
    "expression",
    [
        "(-1)**0.5",
        "1e309",
        "1e200**2",
        "(10**100)**20",
    ],
)
def test_calculator_handles_numeric_edge_cases(
    expression: str,
) -> None:
    result = calculator.invoke({"expression": expression})
    assert result.startswith("Error")
