from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel

from . import config as conf
from .chat import chat_router
from .database import engine

SQLModel.metadata.create_all(engine)

app = FastAPI(docs_url=conf.DOCS_URL, redoc_url=conf.REDOC_URL)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)

# "Tell me about quantum machine learning. Is it related to optimization?"
# "Help me with learning complex numbers in math."
# "I'm interested in Renaissance art, but not religious topics. What domains should I explore?"
