import importlib
import platform
import sys
from importlib.metadata import version

import psutil

PACKAGES = {
    "fastapi": "fastapi",
    "uvicorn": "uvicorn",
    "pydantic": "pydantic",
    "pydantic_settings": "pydantic-settings",
    "numpy": "numpy",
    "faiss": "faiss-cpu",
    "rank_bm25": "rank-bm25",
    "onnxruntime": "onnxruntime",
    "tokenizers": "tokenizers",
    "huggingface_hub": "huggingface-hub",
    "pymupdf": "pymupdf",
    "docx": "python-docx",
    "sqlglot": "sqlglot",
    "google.genai": "google-genai",
    "groq": "groq",
    "reportlab": "reportlab",
    "httpx": "httpx",
    "pytest": "pytest",
}


def main():
    print("========== MINDFUL VERIFICATION ==========")
    print("Python:", sys.version.split()[0])
    print("Platform:", platform.platform())
    print("CPU cores:", psutil.cpu_count())
    print(
        "Available RAM:",
        round(psutil.virtual_memory().available / 1024**3, 2),
        "GiB",
    )

    failures = []

    for module, package in PACKAGES.items():
        try:
            importlib.import_module(module)
            print(f"{package:25} {version(package):15} PASS")
        except Exception as exc:
            print(f"{package:25} FAIL: {exc}")
            failures.append(package)

    print()
    print("Packages verified:", len(PACKAGES) - len(failures))
    print("Failures:", len(failures))

    raise SystemExit(1 if failures else 0)


if __name__ == "__main__":
    main()
