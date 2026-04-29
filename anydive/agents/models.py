from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from anydive.agents import BaseAgent


@dataclass
class AgentResponse:
    agent: BaseAgent
    input: str
    artifacts: list[any]
    output: any


@dataclass
class Intent:
    intent: str
    entities: list[str]
    modifiers: list[str]


@dataclass
class AgentParams:
    prev: AgentResponse
    intent: Intent


@dataclass
class Message:
    content: str
    role: str = "user"
