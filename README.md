# Friday — Personal AI Assistant

A personal AI assistant built with [AgentScope](https://github.com/agentscope-ai/agentscope) and GPT-4o.
Friday can reason, use tools, remember context, and act — all in a simple terminal chat loop.

---

## What Friday can do

| Capability | Example |
|---|---|
| Math & calculations | "What is 18% tip on €47.50?" |
| Run Python code | "Write and run a script that generates 10 random passwords" |
| Run shell commands | "List all .py files in this directory" |
| Read files | "Read the file notes.txt" |
| Write files | "Save my grocery list to shopping.txt" |
| Web search (demo) | "Search for Python async best practices" |
| Weather (demo) | "What's the weather in Stuttgart?" |

---

## Project structure

```
friday-assistant/
├── main.py              ← Entry point, agent setup, chat loop
├── requirements.txt
├── .env.example         ← Copy to .env and fill in your API key
├── workspace/           ← All file read/write operations happen here (auto-created)
└── tools/
    ├── __init__.py
    ├── math_tools.py    ← Safe expression evaluator
    ├── file_tools.py    ← read_file, write_file, list_directory
    └── web_tools.py     ← web_search, get_weather (demo stubs + real API instructions)
```

---

## Setup (step by step)

### 1. Clone AgentScope and install it

```bash
git clone -b main https://github.com/agentscope-ai/agentscope.git
cd agentscope
pip install -e .
cd ..
```

### 2. Clone / copy this project

```bash
# If you downloaded the zip, just extract it.
# If it's already a folder:
cd friday-assistant
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set your OpenAI API key

```bash
# Linux / macOS
export OPENAI_API_KEY=sk-your-key-here

# Windows PowerShell
$env:OPENAI_API_KEY="sk-your-key-here"
```

### 5. Run

```bash
python main.py
```

---

## Example session

```
You: What is 15% of 4750?

Friday: Let me calculate that.
[Tool: calculate] → Result: 712.5

The answer is 712.5.

You: Write a Python script that generates 5 random passwords of 12 characters each

Friday: Sure, I'll write and run that now.
[Tool: execute_python_code] →
  Password 1: Kp#mZ9wXqL2r
  Password 2: ...
  ...

You: Save those passwords to passwords.txt

Friday: [Tool: write_file] → Wrote 'passwords.txt' (238 bytes).
Done! The passwords have been saved to workspace/passwords.txt.
```

---

## Upgrading to real web search / weather

Open `tools/web_tools.py`. Each function has a comment block labelled
`# ── REAL IMPLEMENTATION ──`. Uncomment those lines, add your API keys to
`.env`, and you're set.

- **Web search**: [SerpAPI](https://serpapi.com) — free tier: 100 searches/month
- **Weather**: [OpenWeatherMap](https://openweathermap.org/api) — free tier: 1,000 calls/day

---

## How it works (architecture)

```
User input
    │
    ▼
  Msg (AgentScope message wrapper)
    │
    ▼
ReActAgent (Friday)
  ├── GPT-4o (reasoning + tool selection)
  ├── Toolkit (8 registered tools)
  ├── InMemoryMemory (full conversation history per session)
  └── ReAct loop: Reason → Act → Observe → repeat (max 8 iterations)
    │
    ▼
  Tool execution
    └── Result returned as ToolResponse → back to the agent
    │
    ▼
  Final reply printed to terminal
```

---

## Adding your own tool

1. Create a function that returns a `ToolResponse` object.
2. Write a proper docstring — AgentScope auto-generates the JSON schema from it.
3. Register it in `main.py`.

```python
# Example: a tool that fetches stock prices
from agentscope.tool import ToolResponse
from agentscope.message import TextBlock

def get_stock_price(ticker: str) -> ToolResponse:
    """Get the current stock price for a ticker symbol.

    Args:
        ticker (str):
            The stock ticker symbol, e.g. 'AAPL', 'MSFT'.
    """
    # your logic here
    return ToolResponse(content=[TextBlock(type="text", text=f"{ticker}: $185.20")])

# In main.py → build_agent():
toolkit.register_tool_function(get_stock_price)
```

That's it. Friday will automatically know when and how to use it.