from __future__ import annotations

from pathlib import Path

from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from ..config import config
from ..tools.loads import get_load

PROMPT = (Path(__file__).parent.parent / "prompts" / "check_call.md").read_text()

TOOLS = [get_load]


def build_check_call_agent():
    """Build the check call react agent."""
    llm = ChatOpenAI(model=config.voice.llm_model, temperature=0.3)
    return create_react_agent(llm, TOOLS, prompt=PROMPT)
