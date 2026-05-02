from anydive.agents.base_agent import AgentParams, AgentResponse, BaseAgent
from anydive.chat import Message
from anydive.kb import wikidata as wd
from anydive.llm_service import LLMService

from .prompts import FIND_DOMAINS


class DomainSearchAgent(BaseAgent):
    def __init__(self, llm: LLMService):
        self.qm = wd.QueryManager(user_lang="en")
        self.llm = llm

    def run(self, request: Message, params: AgentParams) -> AgentResponse:
        entities = params.intent.entities
        concepts = [self.qm.find_domain(concept) for concept in entities]
        domains = []
        for c in concepts:
            classes = [list(cl.keys())[0] for cl in c["classes"]]
            instances = [list(inst.keys())[0] for inst in c["instances"]]
            domains += c["facets"] + c["parts"] + classes + instances
        history = [{"role": "system", "content": FIND_DOMAINS}]
        request.content += " Here is my list list of recommendations: " + str(domains)
        history.append(request.dict())
        return AgentResponse(self, request, [domains], self.llm.predict_stream(history))
