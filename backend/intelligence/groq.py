from time import perf_counter

from groq import Groq

from backend.intelligence.schemas import AIRequest, AIResponse


class GroqProvider:
    name = "groq"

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

        client = Groq(
            api_key=self.api_key,
            timeout=timeout,
            max_retries=0,
        )

        try:
            parameters = {
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": request.system_prompt,
                    },
                    {
                        "role": "user",
                        "content": request.user_prompt,
                    },
                ],
                "temperature": request.temperature,
                "max_completion_tokens": request.max_output_tokens,
            }

            if request.json_mode:
                parameters["response_format"] = {
                    "type": "json_object",
                }

            response = client.chat.completions.create(**parameters)

            if not response.choices:
                raise RuntimeError("Groq returned no choices")

            usage = response.usage

            return AIResponse(
                text=response.choices[0].message.content or "",
                provider=self.name,
                model=response.model,
                input_tokens=(usage.prompt_tokens or 0 if usage else 0),
                output_tokens=(usage.completion_tokens or 0 if usage else 0),
                latency_ms=(perf_counter() - started) * 1000,
            )

        finally:
            client.close()
