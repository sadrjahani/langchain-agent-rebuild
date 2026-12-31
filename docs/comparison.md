# ReAct Agent From Scratch vs. LangChain Agent Rebuild

The median end-to-end CLI time was **18.343 seconds** for ReAct Agent From Scratch and **19.682 seconds** for LangChain Agent Rebuild. The difference was **1.339 seconds (7.3%)** relative to the manual implementation. Both followed the requested tool sequence in all three measured runs.

## Task and results

> Use the search tool to find the height of the Eiffel Tower. Then use the calculator tool to double the returned height.

The offline dataset gives a height of 330 meters. The expected answer is 660 meters.

| Metric | ReAct Agent From Scratch | LangChain Agent Rebuild |
|---|---:|---:|
| Warm-up, excluded (s) | 22.411 | 43.448 |
| Round 1 (s) | 17.848 | 18.805 |
| Round 2 (s) | 18.483 | 19.831 |
| Round 3 (s) | 18.343 | 19.682 |
| Median (s) | **18.343** | **19.682** |
| Exit code zero | 3/3 | 3/3 |
| Search followed by calculator, exactly once each | 3/3 | 3/3 |
| Final output contained the number 660 | 3/3 | 3/3 |
| Model and context checks passed | 3/3 | 3/3 |

The CSV records the tool names and a numeric match. The six timed trace files were unavailable for individual review. These checks cannot establish that every argument, unit or final statement was correct.

## What changed in the rebuild?

| Concern | ReAct Agent From Scratch | LangChain Agent Rebuild |
|---|---|---|
| Model interface | OpenAI-compatible Ollama endpoint | ChatOllama |
| Execution | Custom parser and explicit Python loop | Structured tool calls and a LangGraph-backed agent |
| Debugging | Inspect each action and observation | Match each tool result to its request by ID |
| State | Within one question | In-memory checkpoints keyed by thread ID |
| Stopping | Iteration limit | Graph recursion limit |

The manual implementation makes control flow explicit. The rebuild delegates routing to the framework and adds thread-scoped history. In a separate multi-turn trial, the rebuild answered 990 meters when asked to triple the original height. This follow-up is excluded from the shared timing comparison.

### Example trace from a separate live run

The following excerpt comes from a manual LangChain Agent Rebuild session before the timing batch.

```text
action: search {'query': 'height of eiffel tower'}
call_id: f9e15a90-646e-40b0-97d7-31a9fe95f4b3
observation: The Eiffel Tower is about 330 meters tall.
tool_call_id: f9e15a90-646e-40b0-97d7-31a9fe95f4b3
action: calculator {'expression': '330 * 2'}
call_id: 715d837b-2f68-42e9-ba25-7dd90a6e9896
observation: 660
tool_call_id: 715d837b-2f68-42e9-ba25-7dd90a6e9896
```

## Reproduction and interpretation

- [ReAct Agent From Scratch at 504bc07](https://github.com/sadrjahani/react-agent-from-scratch/tree/504bc071ebc95c3e702d482d8f53c992862582dc)
- [LangChain Agent Rebuild at fde3b3a](https://github.com/sadrjahani/langchain-agent-rebuild/tree/fde3b3a55aa28901426acceca47c82ce5bdd0d6f)
- Windows 10, Python 3.13.18, Intel Core i7-8565U, 12 GB RAM, NVIDIA MX250 with 2 GB VRAM.
- Local Ollama model `qwen3:4b-instruct-2507-q4_K_M`, ID `0edcdef34593`, context 4,096 tokens.

Set up each revision with its own virtual environment using `uv sync --locked`. Submit the exact prompt above to `python -m react_agent` as a command-line argument and to `python -m langchain_agent.main` through standard input followed by `exit`. Check the loaded model and context with `ollama ps`.

The local runner started a fresh Python process for each trial. It timed startup through exit, including imports, model calls, tools and CLI processing. Model verification happened outside the timer. LangChain ran first during warm-up. The manual implementation ran first in rounds 1 and 3, and second in round 2.

This is a small, single-machine comparison of two complete applications. Different prompts, client interfaces, startup costs and model caching can affect results. Three repetitions of one explicit task cannot isolate framework overhead or establish general model accuracy.
