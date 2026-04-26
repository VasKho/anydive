import json

import requests as rq


class LLMService:
    def __init__(self, **kwargs):
        self.url = kwargs["url"]
        self.default_request_params = {
          "model": kwargs["model_name"],
          "temperature": 0.6,
        }

    def predict(self, message, model_params: dict[str, str] = {}, stream: bool = False):
        resp = rq.post(
            self.url,
            json={
                **self.default_request_params,
                **model_params,
                "chat_template_kwargs": { "enable_thinking": False },
                "messages": message,
                "stream": stream,
            },
            stream = stream,
        )

        resp_json = resp.json()["choices"][0]["message"]["content"]
        try:
            return json.loads(resp_json)
        except ValueError:
            return resp_json

    def predict_thinking(self, message, model_params: dict[str, str] = {}, stream: bool = False):
        pass
