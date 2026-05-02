import json

from pydantic import ValidationError
from SPARQLWrapper import JSON, SPARQLWrapper

from anydive.agents.base_agent import AgentParams, AgentResponse, BaseAgent, Intent
from anydive.chat import Message
from anydive.config import RERANKER_MODEL_NAME, RERANKER_URL, logger
from anydive.kb import wikidata as wd
from anydive.llm_service import LLMService

from .prompts import NER_INTENT_EXTRACT
from .queries import GET_DESCRIPTION


class IntentExtractionAgent(BaseAgent):
    def __init__(self, llm: LLMService):
        self.llm = llm
        self.reranker = LLMService(
            url=f"{RERANKER_URL}/v1/rerank", model_name=RERANKER_MODEL_NAME
        )
        self.retry_num = 3
        self.sparql = SPARQLWrapper("http://query.wikidata.org/sparql")
        self.sparql.setReturnFormat(JSON)

    def run(self, context: list[Message], params: AgentParams = None) -> AgentResponse:
        logger.info(f"Running {self.__class__.__name__}")
        history = [{"role": "system", "content": NER_INTENT_EXTRACT}]
        history.append(context[-1].dict())
        intent = self.llm.predict(history)
        intent = self.validate_intent(intent)
        intent.entities = self._rerank_entities(context[-1], intent.entities)
        logger.info(f"User intent: {intent.intent}")
        return AgentResponse(
            agent=self.__class__.__name__, input=context[-1].content, output=intent
        )

    def _rerank_entities(self, request: Message, entities: list[str]) -> list[str]:
        if len(entities) == 0:
            return []
        reranked = []
        for entity in entities:
            variants = wd.LookupHandler.lookup(entity, 50)[:5]
            docs = [self.get_description(item["res"]) for item in variants]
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

    def get_description(self, subject: str) -> str:
        self.sparql.setQuery(GET_DESCRIPTION.format(concept=subject, user_lang="en"))
        ret = self.sparql.queryAndConvert()
        res = ret["results"]["bindings"][0]
        label = res["slabel"]["value"] if "slabel" in res else ""
        descr = res["descr"]["value"] if "descr" in res else ""
        return f"{label} {descr}"
