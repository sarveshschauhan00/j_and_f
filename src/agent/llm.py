import json
import os
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

CACHE_FILE = Path(__file__).parent.parent.parent / "llm_cache.json"

class CachedLLM:
    def __init__(self, offline_mode: bool = False, model_name: str = "gpt-5.4"):
        self.offline_mode = offline_mode
        self.model_name = model_name
        self.cache = self._load_cache()
        if not self.offline_mode:
            self.client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", "dummy"))

    def _load_cache(self) -> dict:
        if CACHE_FILE.exists():
            try:
                return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                return {}
        return {}

    def _save_cache(self):
        CACHE_FILE.write_text(json.dumps(self.cache, indent=2, ensure_ascii=False), encoding="utf-8")

    def _get_cache_key(self, messages: list) -> str:
        # Create a deterministic string representation of the messages
        return json.dumps(messages, sort_keys=True)

    def generate(self, messages: list, temperature: float = 0.0) -> str:
        cache_key = self._get_cache_key(messages)
        
        if cache_key in self.cache:
            return self.cache[cache_key]

        if self.offline_mode:
            raise ValueError(f"Offline mode is ON and response is not in cache. Prompt was:\n{messages}")

        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=temperature,
        )
        
        result_text = response.choices[0].message.content
        self.cache[cache_key] = result_text
        self._save_cache()
        return result_text
