from anydive.agents.base_agent import AgentParams, AgentResponse
from anydive.agents.default_answering_agent.impl import DefaultAnsweringAgent
from anydive.agents.domain_search_agent.impl import DomainSearchAgent
from anydive.agents.intent_extraction_agent.impl import IntentExtractionAgent
from anydive.agents.response_refinement_agent.impl import ResponseRefinementAgent
from anydive.chat import Message
from anydive.config import LLM_MODEL_NAME, LLM_SERVICE_URL
from anydive.llm_service import LLMService


class AgentRouter:
    _AGENTS = {
        "find_domains": DomainSearchAgent,
        "refine": ResponseRefinementAgent,
        "unknown": DefaultAnsweringAgent,
    }

    def __init__(self):
        self.llm = LLMService(
            url=f"{LLM_SERVICE_URL}/v1/chat/completions",
            model_name=LLM_MODEL_NAME,
        )

    def run(self, request: Message) -> AgentResponse:
        intent_extractor = IntentExtractionAgent(self.llm)
        resp = intent_extractor.run(request)
        intent = resp.output
        agent = self._AGENTS[intent.intent](self.llm)
        return agent.run(request, AgentParams(resp, intent))
