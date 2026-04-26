from anydive.kb import wikidata as wd
from anydive.llm_service import LLMService

from ._prompts import FIND_DOMAINS


class DomainSearchAgent:
    def __init__(self, llm: LLMService):
        self.qm = wd.QueryManager(user_lang="en")
        self.llm = llm

    def run(self, user_request: str, params: dict[str, any] = {}) -> str:
        entities = params["entities"]
        concepts = [self.qm.find_domain(concept) for concept in entities]
        domains = []
        for c in concepts:
            classes = [list(cl.keys())[0] for cl in c["classes"]]
            instances = [list(inst.keys())[0] for inst in c["instances"]]
            domains += c["facets"] + c["parts"] + classes + instances
        history = [{"role": "system", "content": FIND_DOMAINS}]
        history.append(
            {
                "role": "user",
                "content": user_request
                + " Here is my list list of recommendations: "
                + str(domains),
            }
        )
        return self.llm.predict(history)
