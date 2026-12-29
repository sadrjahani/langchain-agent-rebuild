"""Runtime settings loaded from environment / .env (never committed)."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    ollama_model: str
    ollama_base_url: str
    max_steps: int
    ollama_num_ctx: int


def load_settings() -> Settings:
    load_dotenv()

    num_ctx = int(os.getenv("OLLAMA_NUM_CTX", "4096"))

    if num_ctx <= 0:
        raise ValueError("OLLAMA_NUM_CTX must be positive")

    return Settings(
        ollama_model=os.getenv(
            "OLLAMA_MODEL",
            "qwen3:4b-instruct-2507-q4_K_M",
        ),
        ollama_base_url=os.getenv(
            "OLLAMA_BASE_URL",
            "http://localhost:11434",
        ),
        max_steps=int(os.getenv("MAX_STEPS", "8")),
        ollama_num_ctx=num_ctx,
    )
