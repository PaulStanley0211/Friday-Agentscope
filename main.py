"""
Friday — Personal AI Assistant built with AgentScope + GPT-4o
Run:  python main.py
"""
 
import asyncio
import os
import sys

from dotenv import load_dotenv
load_dotenv()
 
from agentscope.agent import ReActAgent
from agentscope.formatter import OpenAIChatFormatter
from agentscope.memory import InMemoryMemory
from agentscope.message import Msg
from agentscope.model import OpenAIChatModel
from agentscope.tool import Toolkit, execute_python_code, execute_shell_command
 
from tools.file_tools import read_file, write_file, list_directory
from tools.web_tools import web_search, get_weather
from tools.math_tools import calculate
 
 
# ── helpers ──────────────────────────────────────────────────────────────────
 
BANNER = """
╔══════════════════════════════════════════════════════╗
║          Friday — Your Personal AI Assistant         ║
║          Powered by AgentScope + GPT-4o              ║
║  Type 'help' for examples  |  'quit' to exit         ║
╚══════════════════════════════════════════════════════╝
"""
 
HELP_TEXT = """
Example things you can ask Friday:
  • "What is 15% of 4,750?"
  • "Run a Python script that prints the Fibonacci sequence up to 20"
  • "Write a file called notes.txt with my shopping list: milk, eggs, bread"
  • "Read the file notes.txt"
  • "List files in the current directory"
  • "What's the weather in Berlin?" (demo — returns mock data)
  • "Search the web for Python async best practices" (demo)
  • "Execute: import random; print([random.randint(1,100) for _ in range(5)])"
"""
 
 
def build_system_prompt() -> str:
    return (
        "You are Friday, a sharp and friendly personal AI assistant. "
        "You have access to tools for calculations, running Python code, "
        "reading/writing files, web search, and weather lookups. "
        "Always reason step by step before acting. "
        "Be concise and direct — don't over-explain unless asked. "
        "When you use a tool, tell the user what you're doing first."
    )
 
 
# ── agent factory ─────────────────────────────────────────────────────────────
 
def build_agent() -> ReActAgent:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print(
            "\n[ERROR] OPENAI_API_KEY is not set.\n"
            "Export it first:\n"
            "  export OPENAI_API_KEY=sk-...\n"
        )
        sys.exit(1)
 
    model = OpenAIChatModel(
        model_name="gpt-4o",
        api_key=api_key,
        stream=True,
        generate_kwargs={"temperature": 0.3},
    )
 
    # Register all tools
    toolkit = Toolkit()
    toolkit.register_tool_function(execute_python_code)
    toolkit.register_tool_function(execute_shell_command)
    toolkit.register_tool_function(calculate)
    toolkit.register_tool_function(web_search)
    toolkit.register_tool_function(get_weather)
    toolkit.register_tool_function(read_file)
    toolkit.register_tool_function(write_file)
    toolkit.register_tool_function(list_directory)
 
    agent = ReActAgent(
        name="Friday",
        sys_prompt=build_system_prompt(),
        model=model,
        formatter=OpenAIChatFormatter(),
        toolkit=toolkit,
        memory=InMemoryMemory(),
        max_iters=8,
    )
 
    return agent
 
 
# ── main loop ─────────────────────────────────────────────────────────────────
 
async def chat_loop(agent: ReActAgent) -> None:
    print(BANNER)
 
    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nFriday: Goodbye! 👋")
            break
 
        if not user_input:
            continue
 
        if user_input.lower() in ("quit", "exit", "bye"):
            print("Friday: Goodbye! 👋")
            break
 
        if user_input.lower() == "help":
            print(HELP_TEXT)
            continue
 
        msg = Msg(name="user", content=user_input, role="user")
 
        print()
        try:
            response = await agent(msg)
            if response is not None:
                text = response.get_text_content()
                if text:
                    print(f"Friday: {text}")
        except Exception as exc:
            print(f"[Friday encountered an error: {exc}]")
        print()
 
 
def main() -> None:
    agent = build_agent()
    asyncio.run(chat_loop(agent))
 
 
if __name__ == "__main__":
    main()