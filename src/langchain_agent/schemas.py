"""Pydantic input contracts for the three tools."""

from pydantic import BaseModel, Field


class CalculatorInput(BaseModel):
    expression: str = Field(
        min_length=1, max_length=200, description="Math expression, e.g. '2*(3+4)'"
    )


class SearchInput(BaseModel):
    query: str = Field(min_length=1, max_length=200, description="e.g. 'height of eiffel tower'")


class FileLookupInput(BaseModel):
    filename: str = Field(min_length=1, max_length=100, description="e.g. 'notes.txt'")
