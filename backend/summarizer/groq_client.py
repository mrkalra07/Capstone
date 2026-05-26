from openai import OpenAI

from utils.config import settings


class GroqSummarizer:
    def __init__(self) -> None:
        if not settings.groq_api_key:
            raise RuntimeError("GROQ_API_KEY is missing. Add it to your .env file.")
        self.client = OpenAI(
            api_key=settings.groq_api_key,
            base_url=settings.groq_base_url or "https://api.groq.com/openai/v1",
        )

    def complete(self, prompt: str) -> str:
        response = self.client.responses.create(
            model=settings.groq_model,
            input=[
                {
                    "role": "system",
                    "content": "You are an expert document analyst and executive summarizer.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
            max_output_tokens=1800,
        )
        return response.output_text or ""
