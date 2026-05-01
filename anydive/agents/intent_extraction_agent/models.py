from typing import Literal

from pydantic import BaseModel


class Intent(BaseModel):
    intent: Literal["find_domains", "explore_topic", "refine", "unknown"]
    entities: list[str]
    modifiers: list[str]
