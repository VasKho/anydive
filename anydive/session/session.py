from anydive.kb import wikidata as wd
from anydive.llm_service import LLMService

from . import prompts


class UserSession:
    def __init__(self, llm: LLMService):
        self.llm = llm
        self.qmanager = wd.QueryManager(user_lang="en")

    def run(self, request: str):
        intent_dict = self.extract_intent(request)
        items = self.filter_items(request, intent_dict["entities"])
        print(self.find_domains(request, items))

    def extract_intent(self, user_request: str) -> dict[str, str | list[str]]:
        history = [{"role": "system", "content": prompts.NER_INTENT_EXTRACT}]
        history.append({"role": "user", "content": user_request})
        intent_dict = self.llm.predict(history)
        return intent_dict

    def filter_items(self, user_request: str, items: list[str]) -> list[str]:
        stage_input = {
            "request": user_request,
            "items": {
                entity: [
                    {item["res"]: self.qmanager.get_description(item["res"])}
                    for item in wd.LookupHandler.lookup(entity, 50)[:5]
                ]
                for entity in items
            },
        }
        history = [{"role": "system", "content": prompts.FILTER_ITEMS}]
        history.append({"role": "user", "content": str(stage_input)})
        return self.llm.predict(history)

    def find_domains(self, user_request: str, entities: list[str]) -> str:
        concepts = [self.qmanager.find_domain(concept) for concept in entities]
        domains = []
        for c in concepts:
            classes = [list(cl.keys())[0] for cl in c["classes"]]
            instances = [list(inst.keys())[0] for inst in c["instances"]]
            domains += c["facets"] + c["parts"] + classes + instances
        history = [{"role": "system", "content": prompts.FIND_DOMAINS}]
        history.append(
            {
                "role": "user",
                "content": user_request
                + " Here is my list list of recommendations: "
                + str(domains),
            }
        )
        return self.llm.predict(history)
