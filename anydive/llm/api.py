import json

import requests as rq

from .base import LLMService


class LLMApiService(LLMService):
    def __init__(self, **kwargs):
        self.model_name = kwargs["model_name"]
        self.url = kwargs["url"]

    def predict(self, message, max_new_tokens=512):
        resp = rq.post(
            self.url,
            json={"model": self.model_name, "messages": message, "stream": False},
        )
        try:
            return json.loads(resp.json()["message"]["content"])
        except ValueError:
            return resp.json()["message"]["content"]
