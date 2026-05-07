from typing import AsyncGenerator

from langgraph.types import StreamWriter
from SPARQLWrapper import JSON, SPARQLWrapper

from anydive.agents.models import AgentState
from anydive.config import LLM_MODEL_NAME, LLM_SERVICE_URL, logger
from anydive.llm_service import LLMService

from .prompts import FIND_DOMAINS
from .queries import GET_FACET_OF, GET_PART_OF, GET_SIBLINGS, PREFIXES


class DomainSearchAgent:
    def __init__(self):
        logger.info(f"Initialized {self.__class__.__name__}")
        self.llm = LLMService(
            url=f"{LLM_SERVICE_URL}/v1/chat/completions",
            model_name=LLM_MODEL_NAME,
        )
        self.sparql = SPARQLWrapper("http://query.wikidata.org/sparql")
        self.sparql.setReturnFormat(JSON)
        self.siblings_query = PREFIXES + GET_SIBLINGS
        self.facets_query = PREFIXES + GET_FACET_OF
        self.parts_query = PREFIXES + GET_PART_OF

    def predict(self, msg: str, domains: list[str]):
        logger.debug(f"Available domains: {domains}")
        history = [
            {"role": "system", "content": FIND_DOMAINS},
            {"role": "user", "content": f"{msg}\n{str(domains)}"},
        ]
        return self.llm.predict_stream(history)

    def _get_siblings(self, subject: str, rel: str) -> list[dict[str, str]]:
        self.sparql.setQuery(
            self.siblings_query.format(
                concept=subject,
                rel=rel,
                user_lang="en",
            )
        )
        res = self.sparql.queryAndConvert()
        ret_val = []
        for row in res["results"]["bindings"]:
            sibling = row["siblingClassLabel"]["value"]
            parents = row["parentClasses"]["value"].split(",")
            ret_val.append({sibling: parents})
        return ret_val

    def _get_facets(self, subject: str) -> list[str]:
        self.sparql.setQuery(self.facets_query.format(concept=subject, user_lang="en"))
        res = self.sparql.queryAndConvert()
        return [row["facetLabel"]["value"] for row in res["results"]["bindings"]]

    def _get_parts(self, subject: str) -> list[str]:
        self.sparql.setQuery(self.parts_query.format(concept=subject, user_lang="en"))
        res = self.sparql.queryAndConvert()
        return [row["partLabel"]["value"] for row in res["results"]["bindings"]]

    def find_domain(self, subject: str) -> dict[str, list]:
        return {
            "facets": self._get_facets(subject),
            "parts": self._get_parts(subject),
            "classes": self._get_siblings(subject, "wdt:P279"),
            "instances": self._get_siblings(subject, "wdt:P31"),
        }

    async def run(state: AgentState, writer: StreamWriter) -> AsyncGenerator[str, None]:
        agent = DomainSearchAgent()

        entities = state["entities"]
        concepts = [agent.find_domain(concept) for concept in entities]
        domains = []
        for c in concepts:
            classes = [list(cl.keys())[0] for cl in c["classes"]]
            instances = [list(inst.keys())[0] for inst in c["instances"]]
            domains += c["facets"] + c["parts"] + classes + instances

        message = state["messages"][-1].content

        async for chunk in agent.predict(message, domains):
            writer(chunk)
        logger.info(f"Finished {agent.__class__.__name__}")
        return {"recs": domains}
