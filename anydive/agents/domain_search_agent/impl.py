from SPARQLWrapper import JSON, SPARQLWrapper

from anydive.agents.base_agent import AgentParams, AgentResponse, BaseAgent
from anydive.chat import Message
from anydive.config import logger
from anydive.database import user_manager
from anydive.llm_service import LLMService

from .prompts import FIND_DOMAINS
from .queries import GET_FACET_OF, GET_PART_OF, GET_SIBLINGS, PREFIXES


class DomainSearchAgent(BaseAgent):
    def __init__(self, llm: LLMService):
        self.llm = llm
        self.sparql = SPARQLWrapper("http://query.wikidata.org/sparql")
        self.sparql.setReturnFormat(JSON)
        self.siblings_query = PREFIXES + GET_SIBLINGS
        self.facets_query = PREFIXES + GET_FACET_OF
        self.parts_query = PREFIXES + GET_PART_OF

    def run(self, context: list[Message], params: AgentParams) -> AgentResponse:
        logger.info(f"Running {self.__class__.__name__}")
        entities = params.intent.entities
        concepts = [self.find_domain(concept) for concept in entities]
        domains = []
        for c in concepts:
            classes = [list(cl.keys())[0] for cl in c["classes"]]
            instances = [list(inst.keys())[0] for inst in c["instances"]]
            domains += c["facets"] + c["parts"] + classes + instances
        history = [{"role": "system", "content": FIND_DOMAINS}]
        logger.debug(f"Available domains: {domains}")
        context[-1].content += "\n" + str(domains)
        history.append(context[-1].dict())
        return AgentResponse(
            agent=self.__class__.__name__,
            input=context[-1].content,
            artifacts=str(domains),
            output=self.llm.predict_stream(history),
        )

    def get_siblings(self, subject: str, rel: str) -> list[dict[str, str]]:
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

    def get_facets(self, subject: str) -> list[str]:
        self.sparql.setQuery(self.facets_query.format(concept=subject, user_lang="en"))
        res = self.sparql.queryAndConvert()
        return [row["facetLabel"]["value"] for row in res["results"]["bindings"]]

    def get_parts(self, subject: str) -> list[str]:
        self.sparql.setQuery(self.parts_query.format(concept=subject, user_lang="en"))
        res = self.sparql.queryAndConvert()
        return [row["partLabel"]["value"] for row in res["results"]["bindings"]]

    def find_domain(self, subject: str) -> dict[str, list]:
        return {
            "facets": self.get_facets(subject),
            "parts": self.get_parts(subject),
            "classes": self.get_siblings(subject, "wdt:P279"),
            "instances": self.get_siblings(subject, "wdt:P31"),
        }
