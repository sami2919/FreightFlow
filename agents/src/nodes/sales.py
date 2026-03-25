from __future__ import annotations

from pathlib import Path

from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

from ..config import config
from ..tools.fmcsa import verify_mc
from ..tools.loads import search_loads, get_load, book_load
from ..tools.carriers import get_carrier_by_mc, create_carrier
from ..tools.knowledge import get_freight_knowledge

PROMPT = (Path(__file__).parent.parent / "prompts" / "sales.md").read_text()

TOOLS = [verify_mc, search_loads, get_load, book_load, get_carrier_by_mc,
         create_carrier, get_freight_knowledge]


def build_sales_agent():
    """Build the carrier sales react agent."""
    llm = ChatOpenAI(model=config.voice.llm_model, temperature=0.3)
    return create_react_agent(llm, TOOLS, prompt=PROMPT)
