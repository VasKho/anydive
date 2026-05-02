from anydive.agents.base_agent import AgentParams, AgentResponse, BaseAgent
from anydive.chat import Message
from anydive.config import logger
from anydive.llm_service import LLMService

from .prompts import REFINEMENT_PROMPT


class ResponseRefinementAgent(BaseAgent):
    def __init__(self, llm: LLMService):
        self.llm = llm

    def run(self, context: list[Message], params: AgentParams) -> AgentResponse:
        logger.info(f"Running {self.__class__.__name__}")
        context[-1].content = f"""
        {REFINEMENT_PROMPT}
        {context[-1].content}
        **Candidate list:** {params.prev.artifacts}
        """
        history = [msg.dict() for msg in context]
        return AgentResponse(
            agent=self.__class__.__name__,
            input=context[-1].content,
            output=self.llm.predict_stream(history),
        )
