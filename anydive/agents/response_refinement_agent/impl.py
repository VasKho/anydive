from typing import AsyncGenerator

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.types import StreamWriter

from anydive.agents.models import AgentState
from anydive.config import LLM_MODEL_NAME, LLM_SERVICE_URL, logger
from anydive.llm_service import LLMService

from .prompts import REFINEMENT_PROMPT


class ResponseRefinementAgent:
    def __init__(self):
        logger.info(f"Initialized {self.__class__.__name__}")
        self.llm = LLMService(
            url=f"{LLM_SERVICE_URL}/v1/chat/completions",
            model_name=LLM_MODEL_NAME,
        )

    def get_context(self, state: AgentState) -> dict[str, str]:
        mapping = {
            HumanMessage: "user",
            AIMessage: "assistant",
            SystemMessage: "system",
        }
        return [
            {"role": mapping[type(msg)], "content": msg.content}
            for msg in state["messages"]
        ]

    async def run(state: AgentState, writer: StreamWriter) -> AsyncGenerator[str, None]:
        agent = ResponseRefinementAgent()
        context = agent.get_context(state)
        context[-1]["content"] = f"""
        {REFINEMENT_PROMPT}
        {context[-1]["content"]}
        **Candidate list:** {state["recs"]}
        """
        async for chunk in agent.llm.predict_stream(context):
            writer(chunk)
        logger.info(f"Finished {agent.__class__.__name__}")
