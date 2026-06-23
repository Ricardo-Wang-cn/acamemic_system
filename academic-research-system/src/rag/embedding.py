from __future__ import annotations

from pathlib import Path
from typing import Any, List, Sequence

from src.utils.logger import get_logger


logger = get_logger(__name__)


class SentenceTransformerEmbedding:
    """Offline BGE embedding wrapper backed directly by Hugging Face Transformers."""

    def __init__(self, model_name: str = "BAAI/bge-m3") -> None:
        self.model_name = model_name
        self._model: Any = None
        self._tokenizer: Any = None
        self._device = "cpu"

    def _load(self):
        if self._model is not None and self._tokenizer is not None:
            return self._model, self._tokenizer
        try:
            import torch
            from transformers import AutoModel, AutoTokenizer
        except ImportError as error:
            raise RuntimeError(
                "torch and transformers are required for BGE embeddings"
            ) from error

        local_path = _resolve_local_snapshot(self.model_name)
        weights = local_path / "pytorch_model.bin"
        if not weights.exists():
            raise RuntimeError(
                "Cached BGE PyTorch weights do not exist: {}".format(weights)
            )

        if torch.cuda.is_available():
            device = "cuda"
            dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            device = "mps"
            dtype = torch.float16
        else:
            device = "cpu"
            dtype = torch.float32

        logger.info("Loading cached BGE embedding model from %s on %s", local_path, device)
        tokenizer = AutoTokenizer.from_pretrained(
            str(local_path), local_files_only=True
        )
        model = AutoModel.from_pretrained(
            str(local_path),
            local_files_only=True,
            use_safetensors=False,
            dtype=dtype,
            low_cpu_mem_usage=True,
        )
        if device != "cpu":
            model = model.to(device)
        model.eval()
        self._model, self._tokenizer, self._device = model, tokenizer, device
        return model, tokenizer

    def encode(self, texts: Sequence[str]) -> List[List[float]]:
        if not texts:
            return []
        model, tokenizer = self._load()
        import torch

        inputs = tokenizer(
            list(texts),
            padding=True,
            truncation=True,
            max_length=min(int(getattr(tokenizer, "model_max_length", 8192)), 8192),
            return_tensors="pt",
        )
        inputs = {key: value.to(self._device) for key, value in inputs.items()}
        with torch.inference_mode():
            output = model(**inputs)
            # BGE-M3's published sentence-transformers config uses CLS pooling.
            vectors = output.last_hidden_state[:, 0]
            vectors = torch.nn.functional.normalize(vectors, p=2, dim=1)
        return vectors.float().cpu().tolist()


def _resolve_local_snapshot(model_name: str) -> Path:
    explicit_path = Path(model_name).expanduser()
    if explicit_path.exists():
        return explicit_path.resolve()
    try:
        from huggingface_hub import snapshot_download

        cached_path = snapshot_download(repo_id=model_name, local_files_only=True)
    except Exception as error:
        raise RuntimeError(
            "Embedding model is not fully cached locally: {}".format(model_name)
        ) from error
    return Path(cached_path).resolve()
