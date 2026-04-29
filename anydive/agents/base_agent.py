from __future__ import annotations

from abc import ABC
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from anydive.agents import AgentResponse, Message


class BaseAgent(ABC):
    def run(self, request: Message, params: dict[str, any] = {}) -> AgentResponse:
        pass
