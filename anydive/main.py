from fastapi import APIRouter, Body, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel

import anydive.agents as agents
from anydive.agents import AGENTS
from anydive.llm_service import LLMService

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

# app.state.llm = LLMService(
#     url=f"{conf.LLM_SERVICE_URL}/v1/chat/completions",
#     model_name=conf.LLM_MODEL_NAME,
# )

router = APIRouter()


@router.post("/api/message")
def process_request(request: str = Body()):
    return "Sample text"


#     if not request:
#         raise HTTPException(400)

#     intent_extractor = agents.IntentExtractionAgent(app.state.llm)
#     output = intent_extractor.run(request)
#     app.state.history.append(output)

#     intent_dict = output["output"]
#     agent = AGENTS[intent_dict["intent"]](app.state.llm)
#     output = agent.run(request, intent_dict)
#     app.state.history.append(output)
#     return output["output"]


app.include_router(chat_router)
app.include_router(router)

# import anydive.agents as agents
# from anydive.agents import AGENTS
# from anydive.llm_service import LLMService

# # message = "Tell me about quantum machine learning. Is it related to optimization?"
# # message = "Help me with learning complex numbers in math."
# message = "I'm interested in Renaissance art, but not religious topics. What domains should I explore?"

# llm = LLMService(
#     url="http://localhost:8080/v1/chat/completions",
#     model_name="qwen35-2b",
# )


# class UserSession:
#     def __init__(self, llm: LLMService):
#         self.llm = llm
#         self.history = []

#     def process_request(self, request: str):
#         intent_extractor = agents.IntentExtractionAgent(self.llm)
#         output = intent_extractor.run(request)
#         self.history.append(output)

#         intent_dict = output["output"]
#         agent = AGENTS[intent_dict["intent"]](llm)
#         output = agent.run(request, intent_dict)
#         self.history.append(output)


# session = UserSession(llm)
# session.process_request(message)

# print(session.history)
