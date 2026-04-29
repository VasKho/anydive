from anydive.agents.base_agent import BaseAgent
from anydive.agents.models import AgentResponse, Message
from anydive.kb import wikidata as wd
from anydive.llm_service import LLMService

from ._prompts import FILTER_ITEMS, NER_INTENT_EXTRACT


class IntentExtractionAgent(BaseAgent):
    def __init__(self, llm: LLMService):
        self.qm = wd.QueryManager(user_lang="en")
        self.llm = llm

    def run(self, request: Message, params: dict[str, any] = {}) -> AgentResponse:
        history = [{"role": "system", "content": NER_INTENT_EXTRACT}]
        history.append(request)
        intent_dict = self.llm.predict(history)
        intent_dict["entities"] = self._filter_items(request, intent_dict["entities"])
        return AgentResponse(self, request, [], intent_dict)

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
