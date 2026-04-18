import requests

from app.config import settings


class LLMClient:
	def __init__(self):
		self.api_key = settings.OPENROUTER_API_KEY
		self.model = settings.OPENROUTER_MODEL
		self.timeout = settings.OPENROUTER_TIMEOUT
		self.base_url = "https://openrouter.ai/api/v1"

	def generate(self, prompt: str, max_tokens: int = 1024, temperature: float = 0.1) -> str:
		headers = {
			"Authorization": f"Bearer {self.api_key}",
			"Content-Type": "application/json",
		}
		
		response = requests.post(
			f"{self.base_url}/chat/completions",
			headers=headers,
			json={
				"model": self.model,
				"messages": [{"role": "user", "content": prompt}],
				"max_tokens": max_tokens,
				"temperature": temperature,
			},
			timeout=self.timeout,
		)
		response.raise_for_status()
		payload = response.json()
		return payload["choices"][0]["message"]["content"].strip()
