from anydive.llm import LLMApiService
from anydive.session import UserSession

message = "Tell me about quantum machine learning. Is it related to optimization?"
# message = "Help me with learning complex numbers in math."
# message = "I'm interested in Renaissance art, but not religious topics. What domains should I explore?"

llm = LLMApiService(url="http://localhost:11434/api/chat/", model_name="qwen3:1.7b")

session = UserSession(llm)
session.run(message)
