"""Framework-free tool logic.

Mirrors the tool behavior of react-agent-from-scratch (see evals/baseline.md).
"""

import ast
import math
import operator
from collections.abc import Callable
from pathlib import Path
from typing import Any

MAX_FILE_CHARS = 2000

Number = int | float
MAX_INTEGER_BITS = 4096

_BIN: dict[type, Callable[[Any, Any], Any]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}


def _eval(node: ast.AST) -> Number:
    if isinstance(node, ast.Expression):
        return _eval(node.body)

    if isinstance(node, ast.Constant):
        v = node.value

        if isinstance(v, bool) or not isinstance(v, int | float):
            raise ValueError("only numbers are allowed")

        if isinstance(v, float) and not math.isfinite(v):
            raise ValueError("non-finite numbers are not allowed")

        return v

    if isinstance(node, ast.BinOp) and type(node.op) in _BIN:
        left = _eval(node.left)
        right = _eval(node.right)

        if isinstance(node.op, ast.Pow) and abs(right) > 100:
            raise ValueError("exponent too large")

        result = _BIN[type(node.op)](left, right)

        if not isinstance(result, int | float):
            raise ValueError("only real numbers are supported")

        if isinstance(result, int) and result.bit_length() > MAX_INTEGER_BITS:
            raise ValueError("integer result too large")

        if isinstance(result, float) and not math.isfinite(result):
            raise ValueError("non-finite result")

        return result

    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub | ast.UAdd):
        val = _eval(node.operand)
        return -val if isinstance(node.op, ast.USub) else val

    raise ValueError("unsupported expression")


def calculate(expression: str) -> str:
    """Evaluate arithmetic while preserving integer precision."""
    value = _eval(ast.parse(expression.strip(), mode="eval"))

    if isinstance(value, float) and value.is_integer():
        return str(int(value))

    return str(value)


_FACTS = {
    "capital of france": "Paris is the capital of France.",
    "population of france": "France has a population of about 68 million people.",
    "height of eiffel tower": "The Eiffel Tower is about 330 meters tall.",
    "creator of python": "Python was created by Guido van Rossum.",
}


def search_facts(query: str) -> str:
    """Return the fact whose key appears in the query (not a live web search)."""
    q = query.lower()
    return next((fact for key, fact in _FACTS.items() if key in q), "No results found.")


def read_file(filename: str, base_dir: Path) -> str:
    """Read up to MAX_FILE_CHARS from a file confined to base_dir."""
    base = base_dir.resolve()
    target = (base / filename.strip()).resolve()
    if not target.is_relative_to(base):
        return "Error: access outside the data folder is not allowed."
    if not target.is_file():
        return f"Error: file '{filename}' not found in the data folder."
    try:
        with target.open(encoding="utf-8") as file:
            return file.read(MAX_FILE_CHARS)
    except UnicodeDecodeError:
        return f"Error: file '{filename}' is not a UTF-8 text file."
