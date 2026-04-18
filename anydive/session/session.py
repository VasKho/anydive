from anydive.llm import LLMLocalService
from anydive.kb.dbpedia import LookupHandler, QueryManager
import json

from .prompts import *

class TutoringSession:
    def __init__(self, request: str):
        self.llm = LLMLocalService(
            model_name = "Qwen/Qwen3-1.7B"
        )
        self.qmanager = QueryManager(user_lang = "en")
        self.history = [
            {"role": "system", "content": PLANNING_SYSTEM_PROMPT}
        ]
        self.concepts = {}
        self._build_learning_plan(request)

    def _build_learning_plan(self, request: str):
        self.history.append({ "role": "user", "content": request })
        self.plan = json.loads(self.llm.predict(self.history))

    def _lookup_concept(self, concept):
        if concept in self.concepts:
            return self.concepts[concept]

        res = LookupHandler.lookup(concept, max_results=1)[0]
        self.concepts.update({ concept: res })
        return res

    def _process_stage(self, stage):
        for term in stage["concepts"]:
            term = self._lookup_concept(term)
            descr = self.qmanager.get_description(term['res'][0])
            info = self.qmanager.get_misc_info(term['res'][0])

    def learn(self):
        for stage in self.plan:
            self._process_stage(stage)
