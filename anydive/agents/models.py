from typing import Annotated, Literal, TypedDict

from langgraph.graph.message import add_messages
from pydantic import BaseModel


class Intent(BaseModel):
    intent: Literal["find_domains", "explore_topic", "refine", "unknown"]
    entities: list[str]
    modifiers: list[str]


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    intent: str
    entities: list[str]
    modifiers: list[str]
    recs: list[str]
    response: str
