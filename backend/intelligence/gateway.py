import json
import logging
from functools import lru_cache
from time import perf_counter

import httpx
from google.genai.errors import APIError as GeminiAPIError
from groq import APIError as GroqAPIError

from backend.config import get_settings
from backend.intelligence.budget import (
    BudgetExceededError,
    WorkflowBudget,
)
from backend.intelligence.gemini import GeminiProvider
from backend.intelligence.groq import GroqProvider
from backend.intelligence.schemas import (
    AIRequest,
    GatewayResponse,
    ProviderAttempt,
)

logger = logging.getLogger(__name__)

TRANSIENT_STATUS_CODES = {
    "408",
    "500",
    "502",
    "503",
    "504",
}


class ProvidersUnavailableError(RuntimeError):
    def __init__(self, attempts):
        super().__init__("All configured AI providers failed")
        self.attempts = attempts


def estimate_tokens(text: str) -> int:
    return max(
        1,
        (len(text.encode("utf-8")) + 1) // 2,
    )


def get_error_status(exc: Exception):
    status = getattr(exc, "status_code", None)

    if status is None:
        status = getattr(exc, "code", None)

    return status


def safe_error(exc: Exception) -> str:
    status = get_error_status(exc)

    if isinstance(status, int):
        return f"{type(exc).__name__}: {status}"

    if isinstance(status, str) and status.isdigit():
        return f"{type(exc).__name__}: {status}"

    return type(exc).__name__


def is_transient_error(exc: Exception) -> bool:
    status = get_error_status(exc)

    return str(status) in TRANSIENT_STATUS_CODES or isinstance(
        exc,
        (
            httpx.TimeoutException,
            httpx.NetworkError,
        ),
    )


def log_attempt(attempt: ProviderAttempt) -> None:
    logger.warning(
        "AI provider=%s status=%s error=%s latency_ms=%.2f",
        attempt.provider,
        attempt.status,
        attempt.error,
        attempt.latency_ms,
    )


class AIGateway:
    def __init__(self, providers=None):
        settings = get_settings()

        self.timeout = settings.provider_timeout

        if providers is not None:
            self.providers = providers
            return

        available = {
            "gemini": GeminiProvider(
                settings.gemini_api_key.get_secret_value(),
                settings.gemini_model,
            ),
            "groq": GroqProvider(
                settings.groq_api_key.get_secret_value(),
                settings.groq_model,
            ),
        }

        order = [name.strip().lower() for name in settings.provider_order.split(",")]

        if len(order) != 2 or set(order) != set(available):
            raise ValueError("Invalid AI provider order")

        self.providers = [available[name] for name in order]

    def generate(
        self,
        request: AIRequest,
        budget: WorkflowBudget | None = None,
    ) -> GatewayResponse:
        budget = budget if budget is not None else WorkflowBudget.from_settings()

        attempts = []
        retry_scheduled = set()

        estimated_input = (
            estimate_tokens(request.system_prompt + request.user_prompt) + 64
        )

        provider_sequence = list(self.providers)

        for provider in provider_sequence:
            if not provider.configured:
                attempts.append(
                    ProviderAttempt(
                        provider=provider.name,
                        status="skipped",
                        latency_ms=0,
                        error="Provider not configured",
                    )
                )

                continue

            budget.reserve_request(
                estimated_input,
                request.max_output_tokens,
            )

            started = perf_counter()

            timeout = min(
                self.timeout,
                budget.remaining_seconds,
            )

            try:
                response = provider.generate(
                    request,
                    timeout,
                )

            except (
                GeminiAPIError,
                GroqAPIError,
                httpx.HTTPError,
                RuntimeError,
                ValueError,
                TypeError,
                KeyError,
                OSError,
            ) as exc:
                budget.record_usage(
                    estimated_input,
                    request.max_output_tokens,
                )

                attempt = ProviderAttempt(
                    provider=provider.name,
                    status="failed",
                    latency_ms=(perf_counter() - started) * 1000,
                    error=safe_error(exc),
                )

                attempts.append(attempt)
                log_attempt(attempt)

                if is_transient_error(exc) and provider.name not in retry_scheduled:
                    retry_scheduled.add(provider.name)
                    provider_sequence.append(provider)

                    logger.warning(
                        "Scheduled one transient retry for provider=%s",
                        provider.name,
                    )

                continue

            budget.record_usage(
                response.input_tokens or estimated_input,
                response.output_tokens or estimate_tokens(response.text),
            )

            if budget.total_tokens > budget.max_tokens:
                raise BudgetExceededError("Reported token budget exceeded")

            if budget.remaining_seconds <= 0:
                raise BudgetExceededError("Workflow timeout exceeded")

            try:
                if not response.text.strip():
                    raise ValueError("Empty AI response")

                if request.json_mode:
                    parsed = json.loads(response.text)

                    if not isinstance(parsed, dict):
                        raise ValueError("Expected JSON object")

            except ValueError as exc:
                attempt = ProviderAttempt(
                    provider=provider.name,
                    status="failed",
                    latency_ms=response.latency_ms,
                    error=safe_error(exc),
                )

                attempts.append(attempt)
                log_attempt(attempt)

                continue

            attempts.append(
                ProviderAttempt(
                    provider=provider.name,
                    status="success",
                    latency_ms=response.latency_ms,
                )
            )

            logger.info(
                "AI provider=%s model=%s status=success latency_ms=%.2f",
                response.provider,
                response.model,
                response.latency_ms,
            )

            return GatewayResponse(
                response=response,
                attempts=attempts,
            )

        logger.warning(
            "All configured AI providers failed. Attempts=%d",
            len(attempts),
        )

        raise ProvidersUnavailableError(attempts)


@lru_cache
def get_gateway() -> AIGateway:
    return AIGateway()
