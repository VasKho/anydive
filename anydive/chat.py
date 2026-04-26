import json
from datetime import date, datetime

from fastapi import APIRouter, Body
from fastapi.responses import StreamingResponse
from sqlalchemy import JSON, Date
from sqlalchemy.ext.mutable import MutableList
from sqlmodel import Field, Session, SQLModel, delete, select

from anydive.database import engine
from anydive.llm_service import LLMService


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


chat_router = APIRouter()


@chat_router.post("/api/chat/create")
def create_chat():
    with Session(engine) as session:
        now = datetime.now()
        chat = Chat(
            id=int(now.timestamp()),
            title="New Chat",
            messages=[],
            createdAt=now,
        )
        session.add(chat)
        session.commit()
        return chat.to_dict()


@chat_router.get("/api/chat/get/")
def get_chats():
    with Session(engine) as session:
        query = select(Chat)
        chats = session.exec(query).all()
        return [{"title": ch.title, "id": ch.id} for ch in chats]


@chat_router.get("/api/chat/get/{id}")
def get_chat(id: int):
    with Session(engine) as session:
        query = select(Chat).where(Chat.id == id)
        chat = session.exec(query).one()
        return chat


@chat_router.post("/api/chat/delete/{id}")
def delete_chat(id: int):
    with Session(engine) as session:
        query = delete(Chat).where(Chat.id == id)
        session.exec(query)
        session.commit()
    return


@chat_router.post("/api/chat/set_title/{id}")
def set_title(id: int, title: str = Body()):
    with Session(engine) as session:
        query = select(Chat).where(Chat.id == id)
        chat = session.exec(query).one()
        chat.title = title
        session.commit()


@chat_router.post("/api/chat/message/{id}")
async def message(id: int, message: str = Body()):
    msg = json.loads(message)
    with Session(engine) as session:
        query = select(Chat).where(Chat.id == id)
        chat = session.exec(query).first()
        chat.messages.append(msg)
        session.add(chat)
        session.commit()

        def resp_callback(msg):
            with Session(engine) as session:
                query = select(Chat).where(Chat.id == id)
                chat = session.exec(query).first()
                chat.messages.append({"role": "assistant", "content": msg})
                session.add(chat)
                session.commit()

        llm = LLMService(
            url="http://localhost:8080/v1/chat/completions",
            model_name="qwen35-2b",
        )
        return StreamingResponse(
            llm.predict_stream([msg], callback=resp_callback),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "X-Accel-Buffering": "no",
            },
        )
