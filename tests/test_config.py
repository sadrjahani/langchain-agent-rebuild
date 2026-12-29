import pytest

from langchain_agent import config


def test_default_context_window(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(config, "load_dotenv", lambda: False)
    monkeypatch.delenv("OLLAMA_NUM_CTX", raising=False)

    settings = config.load_settings()

    assert settings.ollama_num_ctx == 4096


def test_custom_context_window(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OLLAMA_NUM_CTX", "8192")

    settings = config.load_settings()

    assert settings.ollama_num_ctx == 8192


@pytest.mark.parametrize("value", ["0", "-1", "invalid"])
def test_invalid_context_window(
    monkeypatch: pytest.MonkeyPatch,
    value: str,
) -> None:
    monkeypatch.setenv("OLLAMA_NUM_CTX", value)

    with pytest.raises(ValueError):
        config.load_settings()
