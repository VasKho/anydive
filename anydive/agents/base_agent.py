from __future__ import annotations

from abc import ABC
from dataclasses import dataclass

from anydive.agents.intent_extraction_agent import Intent
from anydive.chat import Message


@dataclass
class AgentResponse:
    agent: BaseAgent
    input: str
    artifacts: list[any]
    output: any


@dataclass
class AgentParams:
    prev: AgentResponse
    intent: Intent


class BaseAgent(ABC):
    def run(self, request: Message, params: AgentParams = None) -> AgentResponse:
        pass
