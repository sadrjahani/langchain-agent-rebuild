"""LangChain tool definitions: name + description + input schema + function."""

from pathlib import Path

from langchain_core.tools import tool

from langchain_agent import tool_logic
from langchain_agent.schemas import CalculatorInput, FileLookupInput, SearchInput

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


@tool("calculator", args_schema=CalculatorInput)
def calculator(expression: str) -> str:
    """Evaluate a math expression using + - * / ** and parentheses."""
    try:
        return tool_logic.calculate(expression)
    except (ValueError, ZeroDivisionError, SyntaxError, OverflowError) as exc:
        return f"Error: tool failed: {exc}"


@tool("search", args_schema=SearchInput)
def search(query: str) -> str:
    """Look up a short fact in a small offline dataset."""
    return tool_logic.search_facts(query)


@tool("file_lookup", args_schema=FileLookupInput)
def file_lookup(filename: str) -> str:
    """Read a text file from the data folder."""
    return tool_logic.read_file(filename, DATA_DIR)


ALL_TOOLS = [calculator, search, file_lookup]
