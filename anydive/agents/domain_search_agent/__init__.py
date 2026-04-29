from anydive.agents.base_agent import BaseAgent
from anydive.agents.models import AgentResponse, Message
from anydive.kb import wikidata as wd
from anydive.llm_service import LLMService

from ._prompts import FIND_DOMAINS


class DomainSearchAgent(BaseAgent):
    def __init__(self, llm: LLMService):
        self.qm = wd.QueryManager(user_lang="en")
        self.llm = llm

    def run(self, request: Message, params: dict[str, any] = {}) -> AgentResponse:
        entities = params["entities"]
        concepts = [self.qm.find_domain(concept) for concept in entities]
        domains = []
        for c in concepts:
            classes = [list(cl.keys())[0] for cl in c["classes"]]
            instances = [list(inst.keys())[0] for inst in c["instances"]]
            domains += c["facets"] + c["parts"] + classes + instances
        history = [{"role": "system", "content": FIND_DOMAINS}]
        request.content += " Here is my list list of recommendations: " + str(domains)
        history.append(request)
        return AgentResponse(self, request, [domains], self.llm.predict(history))
