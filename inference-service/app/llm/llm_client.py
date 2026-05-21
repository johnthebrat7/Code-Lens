import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class LLMClient:
    def __init__(self):
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY not set in .env")
        self.model = os.getenv("LLM_MODEL", "minimax/minimax-m2.5:free")
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
        )

    def generate(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            extra_headers={
                "HTTP-Referer": "http://localhost:8000",
                "X-Title": "RAG Codebase QA",
            },
        )
        return response.choices[0].message.content

    def ping(self) -> bool:
        try:
            self.generate("Reply with just: OK")
            return True
        except Exception as e:
            print(f"LLM ping failed: {e}")
            return False


llm_client = LLMClient()