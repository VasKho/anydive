import asyncio
import json
from collections.abc import Callable

import requests as rq


class LLMService:
    def __init__(self, **kwargs):
        self.url = kwargs["url"]
        self.default_request_params = {
            "model": kwargs["model_name"],
            "temperature": 0.6,
        }

    def predict(self, message, model_params: dict[str, str] = {}, think: bool = False):
        resp = rq.post(
            self.url,
            json={
                **self.default_request_params,
                **model_params,
                "chat_template_kwargs": {"enable_thinking": think},
                "messages": message,
            },
        )

        return resp.json()["choices"][0]["message"]["content"]

    async def predict_stream(
        self,
        message,
        callback: Callable[[str], ...] = lambda x: None,
        model_params: dict[str, str] = {},
        think: bool = False,
    ):
        resp = rq.post(
            self.url,
            json={
                **self.default_request_params,
                **model_params,
                "chat_template_kwargs": {"enable_thinking": think},
                "messages": message,
                "stream": True,
            },
            stream=True,
        )

        ansAccumulator = ""
        for tok in resp.iter_lines():
            if tok:
                tok = tok.decode("utf-8")[6:]
                if tok == "[DONE]":
                    callback(ansAccumulator)
                    break
                delta = json.loads(tok)["choices"][0]["delta"]
                if delta and "content" in delta and delta["content"]:
                    ansAccumulator += delta["content"]
                    yield delta["content"]
                    await asyncio.sleep(0.01)

    def rerank(self, query: str, documents: list[str]) -> dict[str, any]:
        resp = rq.post(
            self.url,
            json={
                **self.default_request_params,
                "query": query,
                "documents": documents,
            },
        )
        return resp.json()["results"]

    def clean_json(self, msg: str) -> str:
        if msg.startswith("```json"):
            msg = msg[7 : len(msg) - 3]
        return msg
