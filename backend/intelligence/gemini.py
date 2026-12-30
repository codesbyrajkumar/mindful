from time import perf_counter

from google import genai
from google.genai import types

from backend.intelligence.schemas import AIRequest, AIResponse


class GeminiProvider:
    name = "gemini"

    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model

    @property
    def configured(self):
        return bool(self.api_key)

    def generate(
        self,
        request: AIRequest,
        timeout: float,
    ) -> AIResponse:
        started = perf_counter()

        client = genai.Client(
            api_key=self.api_key,
            http_options=types.HttpOptions(
                timeout=max(1, int(timeout * 1000)),
                retry_options=types.HttpRetryOptions(
                    attempts=1,
                ),
            ),
        )

        try:
            response = client.models.generate_content(
                model=self.model,
                contents=request.user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=request.system_prompt,
                    temperature=request.temperature,
                    max_output_tokens=request.max_output_tokens,
                    response_mime_type=(
                        "application/json" if request.json_mode else "text/plain"
                    ),
                ),
            )

            usage = response.usage_metadata

            return AIResponse(
                text=response.text or "",
                provider=self.name,
                model=self.model,
                input_tokens=(usage.prompt_token_count or 0 if usage else 0),
                output_tokens=(
                    (usage.candidates_token_count or 0)
                    + (getattr(usage, "thoughts_token_count", 0) or 0)
                    if usage
                    else 0
                ),
                latency_ms=(perf_counter() - started) * 1000,
            )

        finally:
            client.close()
