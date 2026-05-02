from anydive.agents.base_agent import AgentParams, AgentResponse, BaseAgent
from anydive.chat import Message
from anydive.config import logger
from anydive.llm_service import LLMService

from .prompts import DEFAULT_RESPONSE


class DefaultAnsweringAgent(BaseAgent):
    def __init__(self, llm: LLMService):
        self.llm = llm

    def run(self, request: Message, params: AgentParams = None) -> AgentResponse:
        logger.info(f"Running {self.__class__.__name__}")
        history = [{"role": "system", "content": DEFAULT_RESPONSE}]
        history.append(request.dict())
        return AgentResponse(self, request, [], self.llm.predict_stream(history))
