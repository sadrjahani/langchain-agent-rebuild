import pytest
from pydantic import ValidationError

from langchain_agent.schemas import CalculatorInput, FileLookupInput


def test_calculator_rejects_empty() -> None:
    with pytest.raises(ValidationError):
        CalculatorInput(expression="")


def test_file_lookup_rejects_empty() -> None:
    with pytest.raises(ValidationError):
        FileLookupInput(filename="")
