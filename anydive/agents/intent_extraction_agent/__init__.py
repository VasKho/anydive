from anydive.kb import wikidata as wd
from anydive.llm_service import LLMService

from ._prompts import FILTER_ITEMS, NER_INTENT_EXTRACT


class IntentExtractionAgent:
    def __init__(self, llm: LLMService):
        self.qm = wd.QueryManager(user_lang="en")
        self.llm = llm

    def run(self, request: str, params: dict[str, any] = {}):
        history = [{"role": "system", "content": NER_INTENT_EXTRACT}]
        history.append({"role": "user", "content": request})
        intent_dict = self.llm.predict(history)
        intent_dict["entities"] = self._filter_items(request, intent_dict["entities"])
        return intent_dict

    def _filter_items(self, request: str, items: list[str]) -> list[str]:
        stage_input = {
            "request": request,
            "items": {
                entity: [
                    {item["res"]: self.qm.get_description(item["res"])}
                    for item in wd.LookupHandler.lookup(entity, 50)[:5]
                ]
                for entity in items
            },
        }
        history = [{"role": "system", "content": FILTER_ITEMS}]
        history.append({"role": "user", "content": str(stage_input)})
        return self.llm.predict(history)
