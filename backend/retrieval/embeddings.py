from functools import lru_cache

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

from backend.config import get_settings


class EmbeddingEngine:
    dimension = 384

    def __init__(self):
        settings = get_settings()

        model_dir = settings.model_dir / "minilm"

        self.tokenizer = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
        self.tokenizer.no_padding()
        self.tokenizer.no_truncation()

        self.inference_tokenizer = Tokenizer.from_file(
            str(model_dir / "tokenizer.json")
        )

        self.inference_tokenizer.enable_truncation(max_length=256)

        self.inference_tokenizer.enable_padding()

        options = ort.SessionOptions()
        options.intra_op_num_threads = settings.embedding_threads
        options.inter_op_num_threads = 1
        options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL

        self.session = ort.InferenceSession(
            str(model_dir / "onnx/model.onnx"),
            sess_options=options,
            providers=["CPUExecutionProvider"],
        )

        self.input_names = {item.name for item in self.session.get_inputs()}

        self.batch_size = settings.embedding_batch_size

    def encode(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.empty(
                (0, self.dimension),
                dtype=np.float32,
            )

        batches = []

        for start in range(0, len(texts), self.batch_size):
            batch = texts[start : start + self.batch_size]

            encoded = self.inference_tokenizer.encode_batch(batch)

            input_ids = np.asarray(
                [item.ids for item in encoded],
                dtype=np.int64,
            )

            attention_mask = np.asarray(
                [item.attention_mask for item in encoded],
                dtype=np.int64,
            )

            token_type_ids = np.asarray(
                [item.type_ids for item in encoded],
                dtype=np.int64,
            )

            inputs = {
                "input_ids": input_ids,
                "attention_mask": attention_mask,
                "token_type_ids": token_type_ids,
            }

            outputs = self.session.run(
                None,
                {
                    key: value
                    for key, value in inputs.items()
                    if key in self.input_names
                },
            )

            hidden = outputs[0]

            mask = attention_mask[..., None].astype(np.float32)

            pooled = (hidden * mask).sum(axis=1) / np.maximum(mask.sum(axis=1), 1e-9)

            norms = np.linalg.norm(
                pooled,
                axis=1,
                keepdims=True,
            )

            normalized = pooled / np.maximum(norms, 1e-12)

            batches.append(normalized.astype(np.float32))

        return np.ascontiguousarray(np.concatenate(batches, axis=0))


@lru_cache
def get_embedding_engine() -> EmbeddingEngine:
    return EmbeddingEngine()
