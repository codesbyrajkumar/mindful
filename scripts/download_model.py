from huggingface_hub import snapshot_download

from backend.config import get_settings


def main():
    settings = get_settings()
    settings.prepare_directories()

    path = snapshot_download(
        repo_id=settings.embedding_model,
        local_dir=settings.model_dir / "minilm",
        allow_patterns=[
            "onnx/model.onnx",
            "tokenizer.json",
            "tokenizer_config.json",
            "special_tokens_map.json",
            "config.json",
        ],
        max_workers=2,
    )

    print("Embedding model downloaded")
    print("Location:", path)


if __name__ == "__main__":
    main()
