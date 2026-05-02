from abc import ABC
from typing import Any, Literal

from pydantic import BaseModel

from anydive.chat import Message


class Intent(BaseModel):
    intent: Literal["find_domains", "explore_topic", "refine", "unknown"]
    entities: list[str]
    modifiers: list[str]


class AgentResponse(BaseModel):
    agent: str = ""
    input: str = ""
    artifacts: str = []
    output: Any = ""


class AgentParams(BaseModel):
    prev: AgentResponse
    intent: Intent


class BaseAgent(ABC):
    def run(self, context: list[Message], params: AgentParams = None) -> AgentResponse:
        pass
