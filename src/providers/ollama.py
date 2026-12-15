from typing import Dict
from .base import AIProvider


class OllamaProvider(AIProvider):
    name = "ollama"

    def _build_request(self, system_prompt, messages):
        base = self.base_url.rstrip("/") or "http://localhost:11434"
        url = f"{base}/api/chat"
        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": system_prompt}] + messages,
            "stream": False,
        }
        return url, {"Content-Type": "application/json"}, payload

    def _parse_response(self, data: Dict) -> str:
        msg = data.get("message") or {}
        return str(msg.get("content", "")).strip() or "[खाली उत्तर]"
