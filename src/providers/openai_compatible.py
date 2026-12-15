from typing import Dict
from .base import AIProvider


class OpenAICompatibleProvider(AIProvider):
    name = "openai_compatible"

    def _build_request(self, system_prompt, messages):
        url = self.base_url
        if not url.endswith("/chat/completions"):
            url = url.rstrip("/") + "/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": system_prompt}] + messages,
            "temperature": 0.7,
        }
        return url, headers, payload

    def _parse_response(self, data: Dict) -> str:
        choices = data.get("choices") or []
        if not choices:
            return "[कोई उत्तर नहीं मिला]"
        content = choices[0].get("message", {}).get("content", "")
        return str(content).strip() or "[खाली उत्तर]"
