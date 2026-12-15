from typing import Dict
from .base import AIProvider


class AnthropicProvider(AIProvider):
    name = "anthropic"

    def _build_request(self, system_prompt, messages):
        url = self.base_url or "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "max_tokens": 2048,
            "system": system_prompt,
            "messages": messages,
        }
        return url, headers, payload

    def _parse_response(self, data: Dict) -> str:
        content = data.get("content") or []
        texts = [c.get("text", "") for c in content if c.get("type") == "text"]
        return "\n".join(texts).strip() or "[खाली उत्तर]"
