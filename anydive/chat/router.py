from datetime import datetime

from fastapi import APIRouter, Body
from fastapi.responses import StreamingResponse
from sqlmodel import Session, delete, select

from anydive.agents import AgentRouter
from anydive.database import engine
from anydive.llm_service import LLMService

from .models import Chat, Message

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
async def message(id: int, message: Message):
    with Session(engine) as session:
        query = select(Chat).where(Chat.id == id)
        chat = session.exec(query).first()
        chat.messages.append(message.__dict__)
        session.add(chat)
        session.commit()

        def resp_callback(msg):
            with Session(engine) as session:
                query = select(Chat).where(Chat.id == id)
                chat = session.exec(query).first()
                chat.messages.append({"role": "assistant", "content": msg})
                session.add(chat)
                session.commit()

        router = AgentRouter()
        print(
            router.run(
                Message(
                    content="I'm interested in Renaissance art, but not religious topics. What domains should I explore?"
                )
            )
        )
        return "OK"
    # llm = LLMService(
    #     url="http://localhost:8080/v1/chat/completions",
    #     model_name="qwen35-2b",
    # )
    # return StreamingResponse(
    #     llm.predict_stream([msg], callback=resp_callback),
    #     media_type="text/event-stream",
    #     headers={
    #         "Cache-Control": "no-cache",
    #         "X-Accel-Buffering": "no",
    #     },
    # )
