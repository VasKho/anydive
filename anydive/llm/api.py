from .base import LLMService
import requests as rq
import json

class LLMApiService(LLMService):
    def __init__(self, **kwargs):
        self.model_name = kwargs['model_name']
        self.url = kwargs['url']

    def predict(self, messages, max_new_tokens=512):
        resp = rq.post(self.url, json={
            "model": self.model_name,
            "messages": messages,
            "stream": False
        })

        print(resp.json())
        return json.loads(resp.json()["message"]["content"])
