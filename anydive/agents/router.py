from anydive.agents import (
    DefaultAnsweringAgent,
    DomainSearchAgent,
    IntentExtractionAgent,
    ResponseRefinementAgent,
)
from anydive.agents.base_agent import AgentParams, AgentResponse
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

    def run(self, context: list[Message], artifacts: AgentResponse) -> AgentResponse:
        intent_extractor = IntentExtractionAgent(self.llm)
        resp = intent_extractor.run(context)
        intent = resp.output
        agent = self._AGENTS[intent.intent](self.llm)
        return agent.run(context, AgentParams(prev=artifacts, intent=intent))
