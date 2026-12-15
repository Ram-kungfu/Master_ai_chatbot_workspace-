from typing import Dict
from .base import AIProvider


class GeminiProvider(AIProvider):
    name = "gemini"

    def _build_request(self, system_prompt, messages):
        base = self.base_url.rstrip("/")
        url = f"{base}/models/{self.model}:generateContent?key={self.api_key}"
        contents = []
        for m in messages:
            role = "user" if m["role"] == "user" else "model"
            contents.append({"role": role, "parts": [{"text": m["content"]}]})
        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": contents,
            "generationConfig": {"temperature": 0.7},
        }
        return url, {"Content-Type": "application/json"}, payload

    def _parse_response(self, data: Dict) -> str:
        cands = data.get("candidates") or []
        if not cands:
            return "[कोई उत्तर नहीं मिला]"
        parts = cands[0].get("content", {}).get("parts", [])
        texts = [p.get("text", "") for p in parts if "text" in p]
        return "\n".join(texts).strip() or "[खाली उत्तर]"
