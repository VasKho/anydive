from anydive.agents.base_agent import BaseAgent
from anydive.agents.models import AgentResponse, Message
from anydive.kb import wikidata as wd
from anydive.llm_service import LLMService


class ResponseRefinementAgent(BaseAgent):
    def __init__(self, llm: LLMService):
        self.qm = wd.QueryManager(user_lang="en")
        self.llm = llm

    def run(self, request: Message, params: dict[str, any] = {}) -> AgentResponse:
        print("REFINE")
        pass
