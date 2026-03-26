from __future__ import annotations

from pathlib import Path

from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from ..config import config
from ..tools.appointments import check_availability, book_appointment
from ..tools.knowledge import get_freight_knowledge

PROMPT = (Path(__file__).parent.parent / "prompts" / "scheduler.md").read_text()

TOOLS = [check_availability, book_appointment, get_freight_knowledge]


def build_scheduler_agent():
    """Build the appointment scheduler react agent."""
    llm = ChatOpenAI(model=config.voice.llm_model, temperature=0.3)
    return create_react_agent(llm, TOOLS, prompt=PROMPT)
