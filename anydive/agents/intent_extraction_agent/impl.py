import json

from pydantic import ValidationError
from SPARQLWrapper import JSON, SPARQLWrapper

from anydive.agents.models import AgentState, Intent
from anydive.config import (
    LLM_MODEL_NAME,
    LLM_SERVICE_URL,
    RERANKER_MODEL_NAME,
    RERANKER_URL,
    logger,
)
from anydive.kb import wikidata as wd
from anydive.llm_service import LLMService

from .prompts import NER_INTENT_EXTRACT
from .queries import GET_DESCRIPTION


class IntentExtractionAgent:
    def __init__(self):
        logger.info(f"Initialized {self.__class__.__name__}")
        self.llm = LLMService(
            url=f"{LLM_SERVICE_URL}/v1/chat/completions",
            model_name=LLM_MODEL_NAME,
        )
        self.reranker = LLMService(
            url=f"{RERANKER_URL}/v1/rerank",
            model_name=RERANKER_MODEL_NAME,
        )
        self.retry_num = 3
        self.sparql = SPARQLWrapper("http://query.wikidata.org/sparql")
        self.sparql.setReturnFormat(JSON)

    def predict(self, msg: str) -> Intent:
        history = [
            {"role": "system", "content": NER_INTENT_EXTRACT},
            {"role": "user", "content": msg},
        ]
        intent = self.llm.predict(history)
        return self._validate_intent(intent)

    def rerank_entities(self, request: str, entities: list[str]) -> list[str]:
        if len(entities) == 0:
            return []
        reranked = []
        for entity in entities:
            variants = wd.LookupHandler.lookup(entity, 50)[:5]
            docs = [self._get_description(item["res"]) for item in variants]
            best_fit_ind = self.reranker.rerank(request, docs)[0]["index"]
            reranked.append(variants[best_fit_ind]["res"])
        return reranked

    def _validate_intent(self, resp: str) -> Intent:
        for attempt in range(self.retry_num):
            try:
                cleaned = self.llm.clean_json(resp)
                return Intent.model_validate_json(cleaned, strict=True)
            except (json.JSONDecodeError, ValidationError) as e:
                history = [
                    {
                        "content": f"Your previous response was invalid: {e}\n"
                        f"Please fix the JSON: {resp}",
                        "role": "user",
                    }
                ]
                resp = self.llm.predict(history)
        return Intent(intent="unknown", entities=[], modifiers=[])

    def _get_description(self, subject: str) -> str:
        self.sparql.setQuery(GET_DESCRIPTION.format(concept=subject, user_lang="en"))
        ret = self.sparql.queryAndConvert()
        res = ret["results"]["bindings"][0]
        label = res["slabel"]["value"] if "slabel" in res else ""
        descr = res["descr"]["value"] if "descr" in res else ""
        return f"{label} {descr}"

    def run(state: AgentState) -> dict:
        agent = IntentExtractionAgent()
        message = state["messages"][-1].content
        intent = agent.predict(message)
        intent.entities = agent.rerank_entities(message, intent.entities)
        logger.info(f"User intent: {intent.intent}")
        return intent.dict()
