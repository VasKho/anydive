import json
import time
from hashlib import sha1
from typing import AsyncGenerator

from fastapi import APIRouter, Body
from fastapi.responses import StreamingResponse
from sqlmodel import Session, delete, select

from anydive.agents import AgentRouter
from anydive.agents.base_agent import AgentResponse
from anydive.database import engine, user_manager

from .models import Chat, Message

chat_router = APIRouter()


@chat_router.post("/api/chat/create")
def create_chat():
    with Session(engine) as session:
        chat = Chat(id=sha1(str(time.time()).encode("utf-8")).hexdigest())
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
def get_chat(id: str):
    with Session(engine) as session:
        query = select(Chat).where(Chat.id == id)
        chat = session.exec(query).one()
        return chat


@chat_router.post("/api/chat/delete/{id}")
def delete_chat(id: str):
    with Session(engine) as session:
        query = delete(Chat).where(Chat.id == id)
        session.exec(query)
        session.commit()
    return


@chat_router.post("/api/chat/set_title/{id}")
def set_title(id: str, title: str = Body()):
    with Session(engine) as session:
        query = select(Chat).where(Chat.id == id)
        chat = session.exec(query).one()
        chat.title = title
        session.commit()


@chat_router.post("/api/chat/message/{id}")
async def message(id: str, message: Message):
    if not user_manager.user_exists():
        user_manager.create_user("Test User 1", "en")
    with Session(engine) as session:
        query = select(Chat).where(Chat.id == id)
        chat = session.exec(query).first()
        chat.messages.append(message.__dict__)

        router = AgentRouter()
        prev_artifact = AgentResponse()
        if chat.artifacts:
            tmp = json.loads(chat.artifacts)
            prev_artifact = AgentResponse(
                agent=tmp["agent"], artifacts=str(tmp["artifacts"])
            )
        context = [Message(**msg) for msg in chat.messages[-3:]]
        result = router.run(context, prev_artifact)
        result_json = result.model_dump_json(exclude={"input", "output"})
        stream = save_answer(id, result.output)

        chat.artifacts = result_json
        session.add(chat)
        session.commit()

    return StreamingResponse(
        stream,
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


async def save_answer(id: int, generator: AsyncGenerator) -> AsyncGenerator[str, None]:
    collected = ""
    async for tok in generator:
        collected += tok
        yield tok
    with Session(engine) as session:
        query = select(Chat).where(Chat.id == id)
        chat = session.exec(query).first()
        chat.messages.append({"role": "assistant", "content": collected})
        session.add(chat)
        session.commit()
