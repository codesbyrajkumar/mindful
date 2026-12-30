from pydantic import BaseModel, Field


class AIRequest(BaseModel):
    system_prompt: str
    user_prompt: str
    temperature: float = Field(default=0.1, ge=0, le=1)
    max_output_tokens: int = Field(default=1024, ge=1, le=4096)
    json_mode: bool = False


class AIResponse(BaseModel):
    text: str
    provider: str
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    latency_ms: float = 0


class ProviderAttempt(BaseModel):
    provider: str
    status: str
    latency_ms: float
    error: str | None = None


class GatewayResponse(BaseModel):
    response: AIResponse
    attempts: list[ProviderAttempt]
