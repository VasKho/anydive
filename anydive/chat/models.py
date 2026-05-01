from datetime import date
from typing import Literal

from pydantic import BaseModel
from sqlalchemy import JSON, Date
from sqlalchemy.ext.mutable import MutableList
from sqlmodel import Field, SQLModel


class Message(BaseModel):
    content: str
    role: Literal["user", "assistant", "system"] = "user"


class Chat(SQLModel, table=True):
    __tablename__: str = "chats"
    id: int = Field(default=None, primary_key=True)
    title: str
    messages: list[dict[str, str]] = Field(
        default=[], sa_type=MutableList.as_mutable(JSON)
    )
    createdAt: date = Field(sa_type=Date)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "messages": self.messages,
            "createdAt": self.createdAt,
        }
