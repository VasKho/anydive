from anydive.agents import (
    DomainSearchAgent,
    IntentExtractionAgent,
    ResponseRefinementAgent,
)
from anydive.agents.models import (
    AgentParams,
    AgentResponse,
    Intent,
    Message,
)
from anydive.config import LLM_MODEL_NAME, LLM_SERVICE_URL
from anydive.llm_service import LLMService


class AgentRouter:
    _AGENTS = {
        "find_domains": DomainSearchAgent,
        "refine": ResponseRefinementAgent,
    }

    def __init__(self):
        self.llm = LLMService(
            url=f"{LLM_SERVICE_URL}/v1/chat/completions",
            model_name=LLM_MODEL_NAME,
        )

    def run(self, request: Message) -> AgentResponse:
        intent_extractor = IntentExtractionAgent(self.llm)
        resp = intent_extractor.run(request)
        intent = Intent(resp.output)
        agent = self._AGENTS[intent.intent](self.llm)
        return agent.run(request, AgentParams(resp, intent))
