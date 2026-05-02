from typing import Literal

from pydantic import BaseModel
from sqlalchemy import JSON
from sqlalchemy.ext.mutable import MutableList
from sqlmodel import Field, SQLModel


class Message(BaseModel):
    content: str
    role: Literal["user", "assistant", "system"] = "user"


class Chat(SQLModel, table=True):
    __tablename__: str = "chats"
    id: str = Field(default=None, primary_key=True)
    title: str = Field(default="New Chat")
    messages: list[dict[str, str]] = Field(
        default=[], sa_type=MutableList.as_mutable(JSON)
    )
    artifacts: dict[str, str] = Field(default={}, sa_type=JSON)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "messages": self.messages,
        }
