# LangChain Agent Rebuild

[![CI status](https://github.com/sadrjahani/langchain-agent-rebuild/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/sadrjahani/langchain-agent-rebuild/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB)](pyproject.toml)
[![Ruff](https://img.shields.io/badge/Lint-Ruff-6145D4)](#development-checks)
[![Mypy](https://img.shields.io/badge/Types-Mypy-25689D)](#development-checks)
[![LangChain](https://img.shields.io/badge/Agent-LangChain-17645B)](#architecture)
[![Ollama](https://img.shields.io/badge/Local%20LLM-Ollama-343B46)](#configuration)

A local Python agent that searches a small fact table, evaluates arithmetic and reads project files. The CLI shows which tools the model requested, what each tool returned and how the agent used those results across turns.

This project rebuilds [ReAct Agent From Scratch](https://github.com/sadrjahani/react-agent-from-scratch) to compare a hand-written execution loop with LangChain's `create_agent` and LangGraph checkpoints.

**One question, two execution paths.** When asked to double the Eiffel Tower’s height, the model looked up 330 meters and answered 660 directly. When explicitly asked to use both tools, it also called the calculator. The final number was the same. The trace made the difference visible.

[Quick start](#quick-start) · [Example session](#example-session) · [Architecture](#architecture) · [Evaluation](#evaluation) · [Limitations](#limitations)

## Engineering Highlights

- **29 automated tests** passed on the [benchmarked revision](#development-checks).
- A scripted fake LLM makes tool sequences and step limits deterministic in tests.
- Every [tool request and response](#example-session) shares a call ID, so you can follow a multi-tool run.
- Conversation history stays separate for each thread ID.
- Pydantic validates tool inputs. The calculator handles invalid expressions and preserves integer precision.
- A [reproducible comparison](docs/comparison.md) runs the same two-tool task against a from-scratch ReAct agent.
- Ollama runs the model locally without an external LLM API key.

## Quick start

Use Git, Python 3.11 or newer and [uv](https://docs.astral.sh/uv/). The following PowerShell commands check out the measured revision in a fresh directory. If you already have the project open at that revision or a later compatible version, start at `uv sync --locked`.

```powershell
git clone https://github.com/sadrjahani/langchain-agent-rebuild.git langchain-agent-demo
cd langchain-agent-demo
git switch --detach fde3b3a55aa28901426acceca47c82ce5bdd0d6f
uv sync --locked
uv run pytest -q
```

The automated suite uses scripted model responses. You can run it without downloading a model, starting Ollama or providing an API key.

For a live session, install [Ollama](https://ollama.com/download), start the local service and run the following from the repository root. Skip the pull if `ollama list` already shows this model.

```powershell
ollama pull qwen3:4b-instruct-2507-q4_K_M
uv run python -m langchain_agent.main
```

## Example session

At the `you>` prompt, enter one line at a time.

```text
Use the search tool to find the height of the Eiffel Tower. Then use the calculator tool to double the returned height.
Now triple that original height.
Read notes.txt
exit
```

The expected numeric answers are **660 meters** and **990 meters**. The follow-up refers to the original 330 meters. The file request should report that the agent was built in plain Python and the demo is on Friday. A blank line also exits. Wording and tool selection can vary.

Excerpt from a live first turn, with IDs shortened for readability:

```text
action: search {'query': 'height of eiffel tower'}
call_id: f9e15a90…
observation: The Eiffel Tower is about 330 meters tall.
tool_call_id: f9e15a90…
action: calculator {'expression': '330 * 2'}
call_id: 715d837b…
observation: 660
tool_call_id: 715d837b…
```

Match each request ID with the result ID, especially when the same tool appears more than once. The [comparison report](docs/comparison.md) includes the full IDs.

## Architecture

```mermaid
flowchart TD
    U[CLI input] --> A[LangChain agent]
    A <--> S[InMemorySaver by thread ID]
    A --> M[ChatOllama]
    M -->|Tool request| V[Pydantic validation]
    V --> T[Python tool]
    T -->|ToolMessage with call ID| A
    M -->|Final answer| O[CLI trace and reply]
```

[agent.py](src/langchain_agent/agent.py) accepts an injected model and checkpointer. [main.py](src/langchain_agent/main.py) sends only the latest user message and prints new tool events after a turn completes. The checkpointer retains earlier messages for the same thread.

[schemas.py](src/langchain_agent/schemas.py) defines input fields. [tools.py](src/langchain_agent/tools.py) exposes the functions to LangChain. [tool_logic.py](src/langchain_agent/tool_logic.py) keeps the underlying operations independently testable.

| Tool | Argument | Behavior |
|---|---|---|
| `search` | `query` | Looks for a known phrase in a local table of four facts. |
| `calculator` | `expression` | Evaluates a restricted arithmetic syntax tree and preserves integer precision for integer operations. |
| `file_lookup` | `filename` | Resolves the path under [data/](data/) and reads up to 2,000 UTF-8 characters. |

## Configuration

The defaults work without a configuration file. To override them, set environment variables or copy [.env.example](.env.example) to a new local `.env`. Keep personal settings out of Git.

| Variable | Default | Purpose |
|---|---|---|
| `OLLAMA_MODEL` | `qwen3:4b-instruct-2507-q4_K_M` | Local model with tool support |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Native Ollama endpoint |
| `OLLAMA_NUM_CTX` | `4096` | Positive context length in tokens |
| `MAX_STEPS` | `8` | The CLI sets the graph recursion limit to twice this value. A graph step can differ from a model call. |

Run `ollama ps` immediately after a response to inspect the loaded model and context size.

## Evaluation

Both agents ran the explicit two-tool prompt on the same Windows laptop with the same Qwen model and a 4,096-token context. Each application ran once for warm-up and three times for measurement.

| Metric | ReAct Agent From Scratch | LangChain Agent Rebuild |
|---|---:|---:|
| Median end-to-end CLI time | 18.343 s | 19.682 s |
| Search then calculator | 3/3 | 3/3 |
| Final output contained 660 | 3/3 | 3/3 |

The median difference was **1.339 seconds**. The timing included Python startup, imports, model requests, tools and shutdown. One prompt and three repetitions cannot isolate framework overhead. See [method, results and caveats](docs/comparison.md).

### Development checks

```powershell
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest -q
```

The [tests](tests/) cover tool behavior, validation, scripted orchestration, step limits, thread isolation, configuration and printed trace IDs. At [fde3b3a](https://github.com/sadrjahani/langchain-agent-rebuild/commit/fde3b3a), 29 tests passed locally on Windows with Python 3.13.18. [CI run](https://github.com/sadrjahani/langchain-agent-rebuild/actions/runs/52518975408/job/162483269938).

If HTTPX reports a missing SOCKS dependency in a proxy-configured environment, try `uv run --locked --with socksio pytest -q`. This adds the package for that invocation without editing the project lockfile.

## Limitations

- Search uses literal phrase matching. The phrase `height of eiffel tower` matches, while inserting `the` before `Eiffel Tower` can produce no results.
- The CLI uses one demo thread. Exiting clears the in-memory conversation. A multi-user service would need separate authorized sessions.
- The model can skip tools or make arithmetic mistakes. Inspect the trace when tool use matters.
- The file tool is intended for the repository checkout. Keep only shareable sample data under `data/` because tool results can appear in the terminal and model context.
