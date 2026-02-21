# Agents Architecture

This document describes the agent architecture used in the Lightweight Personal AI Telegram Assistant.

## Overview

The assistant uses LangChain's `create_tool_calling_agent` to provide a flexible and extensible agent layer. The agent is powered by an OpenAI model (default: `gpt-4.1-mini`) and maintains conversation history in memory.

## Core Components

1. **Model**: `ChatOpenAI` from `langchain-openai`. Configured with streaming enabled to provide real-time responses to the user.
2. **Memory**: A simple in-memory dictionary mapping `chat_id` to a list of `BaseMessage` objects (`HumanMessage` and `AIMessage`). The history is trimmed to `MAX_HISTORY` to prevent exceeding the model's context window.
3. **Prompt**: A `ChatPromptTemplate` that includes:
   - The system prompt (defined directly in `src/agent.py`).
   - The conversation history (`MessagesPlaceholder`).
   - The user's input.
   - An agent scratchpad (`MessagesPlaceholder`) for tool execution steps.
4. **Tools**: A list of Python functions decorated with `@tool` that the agent can call to perform actions.

## Adding Tools

To give the agent new capabilities, you can define tools in `src/agent.py`.

### Example Tool

```python
from langchain_core.tools import tool
from datetime import datetime

@tool
def get_current_time() -> str:
    """Get the current date and time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
```

After defining the tool, add it to the `tools` list:

```python
tools = [get_current_time]
```

The agent will automatically understand when to use the tool based on its docstring and signature.

## Streaming

The agent uses `astream_events` (when tools are enabled) or `astream` (when no tools are used) to stream the response back to the Telegram bot. The bot progressively edits a placeholder message to show the response as it is generated.
