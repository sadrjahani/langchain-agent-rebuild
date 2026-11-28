# Baseline: react-agent-from-scratch

## 1. Scope

### Purpose

This baseline documents the observable behavior and core capabilities of the original `react-agent-from-scratch` implementation.

It serves as the reference point for evaluating the LangChain-based rebuild. The goal is to compare both implementations using the same tool behaviors and multi-tool scenario, rather than relying on subjective impressions.

### Reference Repository

- Repository: https://github.com/sadrjahani/react-agent-from-scratch
- Branch: `main`
- Commit: `504bc071ebc95c3e702d482d8f53c992862582dc`
- Commit subject: `fix(cli): point console script to CLI entrypoint`

### Coverage

This baseline covers:

- Tool inventory and input/output behavior.
- Tool validation, limitations, and error behavior.
- A shared multi-tool scenario involving search and calculator.
- Verification status of documented and executed behaviors.

### Evidence and Verification Policy

Each behavior must be distinguished by its evidence level:

- **Source-verified:** Confirmed by inspecting the implementation.
- **Test-verified:** Confirmed by an automated test.
- **Runtime-verified:** Confirmed by executing the original implementation.
- **Illustrative:** Shown in documentation or examples but not independently executed.

Documented examples must not be presented as runtime results unless they have actually been executed.

### Out of Scope

This baseline does not attempt to document every internal implementation detail or benchmark model quality, latency, or cost.

Those aspects may be evaluated separately when the comparison scope requires them.

## 2. Tool Inventory

The original agent exposes three tools:

| Tool | Purpose | Input | Output |
|---|---|---|---|
| `calculator` | Evaluate basic mathematical expressions | Expression as a string | Numeric result as a string; exceptions for failures |
| `search` | Search a fixed set of built-in facts | Query as a string | Matching fact or `No results found.` |
| `file_lookup` | Read a text file under the `data/` directory | Filename as a string | Up to 2,000 characters of file content or an error |

### 2.1 Calculator

- Accepts a mathematical expression as a string.
- Supports numeric constants, addition, subtraction, multiplication, division, exponentiation, parentheses, and unary plus/minus. Modulo (`%`) is not supported.
- Uses Python AST parsing with an explicit allowlist of supported syntax; it does not use Python `eval()`.
- Maximum expression length: 200 characters.
- Maximum absolute exponent: 100.
- Returns the calculated numeric result as a string when the expression is valid.

**Evidence:** Source-verified.

### 2.2 Search

- Searches a fixed collection of four built-in facts.
- Matching is case-insensitive and based on whether a stored fact key appears in the query.
- Returns the matching fact when a key is found.
- Returns `No results found.` when no key matches.
- Does not perform live web search.

**Evidence:** Source-verified.

### 2.3 File Lookup

- Looks for files inside the `data/` directory.
- Resolves the target path and prevents access outside the data directory.
- Reads UTF-8 text, with a maximum read length of 2,000 characters.
- Returns an error when the file does not exist, is outside the allowed directory, or is not UTF-8 text.
- Returns file content directly; it does not accept a keyword or search within the file.

**Evidence:** Source-verified.

## 3. Error Behavior

Error handling is implemented at two levels: individual tools and the agent loop.

### 3.1 Tool-Level Behavior

| Tool | Condition | Behavior |
|---|---|---|
| `calculator` | Expression exceeds 200 characters | Raises `ValueError("expression too long")` |
| `calculator` | Absolute exponent exceeds 100 | Raises `ValueError("exponent too large")` |
| `calculator` | Unsupported syntax or operator | Raises `ValueError("unsupported expression")` |
| `calculator` | Invalid Python expression syntax | Raises `SyntaxError` |
| `calculator` | Division by zero | Raises `ZeroDivisionError` |
| `search` | No stored fact matches the query | Returns `No results found.` |
| `file_lookup` | Target path is outside `data/` | Returns an `Error:` message |
| `file_lookup` | File does not exist | Returns an `Error:` message |
| `file_lookup` | File is not valid UTF-8 text | Returns an `Error:` message |

The calculator does not catch its own exceptions. They propagate to the agent loop.

The file lookup tool returns expected file-related errors as strings rather than raising exceptions. Unexpected exceptions during file access can propagate to the agent loop.

### 3.2 Agent Loop Error Handling

The agent loop handles several failure cases:

| Condition | Observation |
|---|---|
| Parser returns an error | `Error: <parser message>` |
| Model requests an unknown tool | `Error: unknown tool '<tool>'. Available: <tool list>` |
| Tool execution raises an exception | `Error: tool failed: <exception message>` |

On a non-final model call, after handling these cases, the loop records the observation in the trace and appends it to the conversation as a user message beginning with `Observation:`. The model can then respond to the observation in the next iteration if the iteration budget allows another model call.

If the last allowed model response is not a final answer, the loop checks the iteration limit before creating an error observation or executing a tool action. It returns `answer: None` and `finished: False` without invoking the requested tool or appending an observation. This prevents a tool action from running when there is no subsequent model call to process its observation.

If a tool returns an error string directly, such as a file lookup error, that string is passed through as the observation without being wrapped as a tool exception.

The LLM call itself is not protected by a try/except block inside the agent loop. An exception raised by the LLM call propagates out of the loop.

**Evidence:** Source-verified.

**Source files:** `src/react_agent/tools.py`, `src/react_agent/parser.py`, and `src/react_agent/loop.py` at the reference commit documented in Section 1.

## 4. Multi-Tool Scenario

### Scenario

**User question:**

"What is twice the height of the Eiffel Tower?"

The agent needs to retrieve the Eiffel Tower's height using the offline `search` tool and then calculate twice that value using the `calculator` tool.

### Documented Exchange

The following exchange is taken from the original project's README:

```text
Thought: I need the height of the Eiffel Tower.
Action: search
Action Input: height of eiffel tower
Observation: The Eiffel Tower is about 330 meters tall.
Thought: I can double that value.
Action: calculator
Action Input: 330*2
Observation: 660
Final Answer: 660 meters
```

### Expected Tool Sequence

1. `search` retrieves the stored Eiffel Tower height.
2. `calculator` multiplies the retrieved value by two.
3. The agent returns the final answer: `660 meters`.

**Evidence:** Illustrative. This exchange is documented in the original README but has not been independently runtime-verified as part of this baseline.

**Source:** Original repository `README.md` at the reference commit documented in Section 1.
