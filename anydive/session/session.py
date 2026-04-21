from anydive.kb import wikidata as wd
from anydive.llm import LLMApiService

from . import prompts


class UserSession:
    def __init__(self, llm: LLMApiService):
        self.llm = llm
        self.qmanager = wd.QueryManager(user_lang="en")
        self.history = [{"role": "system", "content": prompts.NER_INTENT_EXTRACT}]
        self.concepts = {}

    def run(self, request: str):
        intent_dict = self.extract_intent(request)
        items = self.filter_items(request, intent_dict["entities"])
        print(items)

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
