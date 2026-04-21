from anydive.agents import *
from anydive.llm_service import LLMService

# from anydive.session import UserSession

# message = "Tell me about quantum machine learning. Is it related to optimization?"
# message = "Help me with learning complex numbers in math."
message = "I'm interested in Renaissance art, but not religious topics. What domains should I explore?"

llm = LLMService(url="http://localhost:8080/v1/chat/completions", model_name="qwen35-2b")

# session = UserSession(llm)
# session.run(message)


class AgentRouter:
    _ROUTES = {
        "find_domains": DomainSearchAgent,
    }

    def __init__(self, llm: LLMService):
        self.llm = llm

    def route(self, request: str):
        intent_extractor = IntentExtractionAgent(self.llm)
        intent_dict = intent_extractor.run(request)
        agent = self._ROUTES[intent_dict["intent"]](self.llm)
        print(agent.run(request, intent_dict["entities"]))


router = AgentRouter(llm)
router.route(message)
