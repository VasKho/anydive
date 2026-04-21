from abc import ABC


class LLMService(ABC):
    def __init__(self, **kwargs):
        pass

    def predict(self, message):
        pass
