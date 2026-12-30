from time import perf_counter

from google import genai
from google.genai import types
from groq import Groq

from backend.config import get_settings


def check_gemini() -> bool:
    settings = get_settings()
    key = settings.gemini_api_key.get_secret_value()

    if not key:
        print("Gemini: NOT CONFIGURED")
        return False

    start = perf_counter()

    try:
        with genai.Client(
            api_key=key,
            http_options=types.HttpOptions(timeout=30000),
        ) as client:
            response = client.models.generate_content(
                model=settings.gemini_model,
                contents="Reply with exactly the word READY.",
                config=types.GenerateContentConfig(
                    max_output_tokens=128,
                    temperature=0,
                ),
            )

        text = (response.text or "").strip()
        elapsed = perf_counter() - start

        print("Gemini model:", settings.gemini_model)
        print("Gemini response:", text)
        print(f"Gemini latency: {elapsed:.3f}s")

        return bool(text)

    except Exception as exc:
        print("Gemini error type:", type(exc).__name__)
        print("Gemini status:", getattr(exc, "code", "unknown"))
        return False


def check_groq() -> bool:
    settings = get_settings()
    key = settings.groq_api_key.get_secret_value()

    if not key:
        print("Groq: NOT CONFIGURED")
        return False

    start = perf_counter()

    try:
        with Groq(
            api_key=key,
            timeout=30,
            max_retries=0,
        ) as client:
            response = client.chat.completions.create(
                model=settings.groq_model,
                messages=[
                    {
                        "role": "user",
                        "content": "Reply with exactly the word READY.",
                    }
                ],
                max_completion_tokens=128,
                temperature=0,
            )

        text = (response.choices[0].message.content or "").strip()

        elapsed = perf_counter() - start

        print("Groq model:", settings.groq_model)
        print("Groq response:", text)
        print(f"Groq latency: {elapsed:.3f}s")

        return bool(text)

    except Exception as exc:
        print("Groq error type:", type(exc).__name__)
        print(
            "Groq status:",
            getattr(exc, "status_code", "unknown"),
        )
        return False


if __name__ == "__main__":
    gemini = check_gemini()
    groq = check_groq()

    print()
    print("Gemini:", "PASS" if gemini else "FAIL")
    print("Groq:", "PASS" if groq else "FAIL")
    print(f"Providers available: {sum([gemini, groq])}/2")

    raise SystemExit(0 if gemini and groq else 1)
