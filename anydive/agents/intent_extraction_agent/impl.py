import json

from pydantic import ValidationError

from anydive.agents.base_agent import AgentParams, AgentResponse, BaseAgent
from anydive.chat import Message
from anydive.config import RERANKER_MODEL_NAME, RERANKER_URL
from anydive.kb import wikidata as wd
from anydive.llm_service import LLMService

from .models import Intent
from .prompts import NER_INTENT_EXTRACT


class IntentExtractionAgent(BaseAgent):
    def __init__(self, llm: LLMService):
        self.qm = wd.QueryManager(user_lang="en")
        self.llm = llm
        self.reranker = LLMService(
            url=f"{RERANKER_URL}/v1/rerank", model_name=RERANKER_MODEL_NAME
        )
        self.retry_num = 3

    def run(self, request: Message, params: AgentParams = None) -> AgentResponse:
        history = [{"role": "system", "content": NER_INTENT_EXTRACT}]
        history.append(request.dict())
        intent = self.llm.predict(history)
        intent = self.validate_intent(intent)
        intent.entities = self._rerank_entities(request, intent.entities)
        return AgentResponse(self, request, [], intent)

    def _rerank_entities(self, request: Message, entities: list[str]) -> list[str]:
        if len(entities) == 0:
            return
        reranked = []
        for entity in entities:
            variants = wd.LookupHandler.lookup(entity, 50)[:5]
            docs = [self.qm.get_description(item["res"]) for item in variants]
            best_fit_ind = self.reranker.rerank(request.content, docs)[0]["index"]
            reranked.append(variants[best_fit_ind]["res"])
        return reranked

    def validate_intent(self, resp: str) -> Intent:
        for attempt in range(self.retry_num):
            try:
                cleaned = self.llm.clean_json(resp)
                return Intent.model_validate_json(cleaned, strict=True)
            except (json.JSONDecodeError, ValidationError) as e:
                history = [
                    Message(
                        f"Your previous response was invalid: {e}\n"
                        f"Please fix the JSON: {resp}"
                    ).__dict__
                ]
                resp = self.llm.predict(history)
        return Intent(intent="unknown", entities=[], modifiers=[])
