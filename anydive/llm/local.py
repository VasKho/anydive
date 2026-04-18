from .base import LLMService
from transformers import AutoModelForCausalLM, AutoTokenizer
import os

class LLMLocalService(LLMService):
    def __init__(self, **kwargs):
        self.model_name = kwargs['model_name']
        self.save_path = ".models/{}".format(self.model_name)
        try:
            self._load_local_model()
        except Exception:
            self._download_model()

    def _load_local_model(self):
        self.tokenizer = AutoTokenizer.from_pretrained(
            self.save_path,
            local_files_only=True,
            fix_mistral_regex=True,
        )
        self.model = AutoModelForCausalLM.from_pretrained(
            self.save_path,
            local_files_only=True,
            dtype="auto",
            device_map="auto",
        )

    def _download_model(self):
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            dtype="auto",
            device_map="auto"
        )
        os.makedirs(self.save_path, exist_ok=True)
        self.model.save_pretrained(self.save_path)
        self.tokenizer.save_pretrained(self.save_path)

    def predict(self, messages, max_new_tokens=512):
        text = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=False,
            enable_thinking=False,
        )
        model_inputs = self.tokenizer(
            [text],
            return_tensors="pt"
        ).to(self.model.device)

        generated_ids = self.model.generate(
            **model_inputs,
            max_new_tokens=512
        )

        output_ids = generated_ids[0][len(model_inputs.input_ids[0]):].tolist()
        try:
            index = len(output_ids) - output_ids[::-1].index(151668)
        except ValueError:
            index = 0

        response = self.tokenizer.decode(output_ids[index:], skip_special_tokens=True).strip("\n")
        return response
