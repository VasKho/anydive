from typing import AsyncGenerator

from langgraph.types import StreamWriter

from anydive.agents.models import AgentState
from anydive.config import LLM_MODEL_NAME, LLM_SERVICE_URL, logger
from anydive.llm_service import LLMService

from .prompts import DEFAULT_RESPONSE


class DefaultAnsweringAgent:
    def __init__(self):
        logger.info(f"Initialized {self.__class__.__name__}")
        self.llm = LLMService(
            url=f"{LLM_SERVICE_URL}/v1/chat/completions",
            model_name=LLM_MODEL_NAME,
        )

    async def run(state: AgentState, writer: StreamWriter) -> AsyncGenerator[str, None]:
        agent = DefaultAnsweringAgent()
        message = state["messages"][-1].content
        history = [
            {"role": "system", "content": DEFAULT_RESPONSE},
            {"role": "user", "content": message},
        ]

        async for chunk in agent.llm.predict_stream(history):
            writer(chunk)
        logger.info(f"Finish {agent.__class__.__name__}")
