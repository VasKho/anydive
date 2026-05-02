from anydive.agents.base_agent import AgentParams, AgentResponse, BaseAgent
from anydive.chat import Message
from anydive.kb import wikidata as wd
from anydive.llm_service import LLMService


class ResponseRefinementAgent(BaseAgent):
    def __init__(self, llm: LLMService):
        self.qm = wd.QueryManager(user_lang="en")
        self.llm = llm

    def run(self, request: Message, params: AgentParams) -> AgentResponse:
        print("REFINE")
        pass
