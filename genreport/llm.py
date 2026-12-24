"""Any function `llm(system, user) -> str` works. This one uses the OpenAI API,
or any OpenAI-compatible server (vLLM, Ollama, LM Studio) via OPENAI_BASE_URL."""
import os


class OpenAIChat:
    def __init__(self, model: str | None = None, temperature: float = 0.0):
        from openai import OpenAI

        self.client = OpenAI()  # reads OPENAI_API_KEY and OPENAI_BASE_URL
        self.model = model or os.getenv("LLM_MODEL", "gpt-4o")
        self.temperature = temperature

    def __call__(self, system: str, user: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            temperature=self.temperature,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        )
        return response.choices[0].message.content or ""
