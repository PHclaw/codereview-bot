"""Anthropic Claude LLM"""
import httpx
from config import settings


class AnthropicLLM:
    def __init__(self):
        self.api_key = settings.LLM_API_KEY
        self.model = settings.LLM_MODEL or "claude-3-5-sonnet-20241022"

    async def review(self, prompt: str) -> str:
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        payload = {
            "model": self.model,
            "max_tokens": 2048,
            "messages": [{"role": "user", "content": prompt}],
        }
        async with httpx.AsyncClient(base_url="https://api.anthropic.com/v1") as client:
            r = await client.post("/messages", headers=headers, json=payload, timeout=60)
            r.raise_for_status()
            data = r.json()
            return data["content"][0]["text"]
