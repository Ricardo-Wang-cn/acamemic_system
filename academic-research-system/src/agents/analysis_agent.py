from __future__ import annotations

import json
import re
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from src.core.state import PaperAnalysis, PaperMetadata, RagDocument
from src.utils.error_handler import ModelUnavailableError
from src.utils.logger import get_logger


logger = get_logger(__name__)


REQUIRED_FIELDS = (
    "method_category",
    "research_problem",
    "core_method",
    "key_contributions",
    "limitations",
    "application_scenarios",
    "relevance_score",
    "recommended_use_in_report",
    "confidence",
)

# Fields the training schema uses instead of our canonical names.
# Key: canonical name → list of acceptable aliases the model might output.
ALIAS_FIELDS: Dict[str, List[str]] = {
    "relevance_score": ["relevance_to_query"],
}


class AnalysisAgent:
    def __init__(
        self,
        model_path: str,
        enabled: bool = True,
        allow_fallback: bool = True,
        device: str = "auto",
        max_new_tokens: int = 700,
        temperature: float = 0.1,
    ) -> None:
        self.model_path = model_path
        self.enabled = enabled
        self.allow_fallback = allow_fallback
        self.device_preference = device
        self.max_new_tokens = max_new_tokens
        self.temperature = temperature
        self._model = None
        self._tokenizer = None
        self._device = "cpu"
        self._load_lock = threading.Lock()
        self.last_backend = "not_invoked"

    def analyze(
        self,
        paper: PaperMetadata,
        research_topic: str,
        rag_documents: Optional[List[RagDocument]] = None,
    ) -> PaperAnalysis:
        if self.enabled:
            try:
                prompt = self._prompt(paper, research_topic, rag_documents or [])
                result = self._generate_valid_analysis(prompt, paper.get("title", ""))
                result["analysis_backend"] = "qwen2.5-1.5b-paper-analysis-merged"
                self.last_backend = result["analysis_backend"]
                return result
            except Exception as error:
                if not self.allow_fallback:
                    raise
                logger.warning("Local analysis model unavailable; using explicit fallback: %s", error)
        result = self._fallback(paper, research_topic)
        self.last_backend = "rule_based_fallback"
        return result

    def _load(self) -> Tuple[Any, Any]:
        if self._model is not None and self._tokenizer is not None:
            return self._model, self._tokenizer
        with self._load_lock:
            return self._load_locked()

    def _load_locked(self) -> Tuple[Any, Any]:
        if self._model is not None and self._tokenizer is not None:
            return self._model, self._tokenizer
        if not Path(self.model_path).exists():
            raise ModelUnavailableError("Merged model path does not exist: {}".format(self.model_path))
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer
        except ImportError as error:
            raise ModelUnavailableError(
                "Install torch and transformers to use the fine-tuned Analysis Agent"
            ) from error

        device = self.device_preference
        if device == "auto":
            if torch.cuda.is_available():
                device = "cuda"
            elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
                device = "mps"
            else:
                device = "cpu"
        dtype = torch.float32
        if device == "cuda":
            dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        elif device == "mps":
            dtype = torch.float16

        logger.info("Loading merged Analysis Agent model on %s", device)
        tokenizer = AutoTokenizer.from_pretrained(
            self.model_path, **_tokenizer_load_kwargs(self.model_path)
        )
        model = AutoModelForCausalLM.from_pretrained(
            self.model_path,
            dtype=dtype,
            trust_remote_code=True,
            low_cpu_mem_usage=True,
        )
        if device != "cpu":
            model = model.to(device)
        model.eval()
        self._model, self._tokenizer, self._device = model, tokenizer, device
        return model, tokenizer

    def _generate(self, prompt: str) -> str:
        model, tokenizer = self._load()
        import torch

        messages = [
            {
                "role": "system",
                "content": "你是论文分析 Agent。严格输出一个 JSON 对象，不要输出解释或 Markdown。",
            },
            {"role": "user", "content": prompt},
        ]
        rendered = tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = tokenizer(rendered, return_tensors="pt")
        inputs = {key: value.to(self._device) for key, value in inputs.items()}
        generation = {
            "max_new_tokens": self.max_new_tokens,
            "do_sample": self.temperature > 0,
            "pad_token_id": tokenizer.eos_token_id,
        }
        if self.temperature > 0:
            generation["temperature"] = self.temperature
            generation["top_p"] = 0.9
        with torch.inference_mode():
            output = model.generate(**inputs, **generation)
        generated = output[0][inputs["input_ids"].shape[1] :]
        return tokenizer.decode(generated, skip_special_tokens=True).strip()

    def _generate_valid_analysis(self, prompt: str, title: str) -> PaperAnalysis:
        raw = ""
        last_error: Optional[ValueError] = None
        for attempt in range(1):
            raw = self._generate(prompt)
            try:
                return normalize_analysis(extract_json(raw), title)
            except ValueError as error:
                last_error = error
        assert last_error is not None
        raise ValueError(
            "{}; model output prefix={!r}".format(last_error, raw[:1000])
        ) from last_error

    def _prompt(
        self, paper: PaperMetadata, topic: str, rag_documents: List[RagDocument]
    ) -> str:
        context = "\n\n".join(doc.get("content", "")[:300] for doc in rag_documents[:2])
        return (
            "研究主题：{topic}\n"
            "标题：{title}\n"
            "年份：{year}\n"
            "摘要：{abstract}\n"
            "背景：{context}\n\n"
            "请判断该论文更适合作为技术背景、代表性工作、方法对比还是未来方向材料。\n"
            "只输出一个合法 JSON 对象，禁止 Markdown 和解释。字段类型严格：\n"
            "method_category/research_problem/core_method/recommended_use_in_report 必为字符串；\n"
            "key_contributions/limitations/application_scenarios 必为字符串数组；\n"
            "relevance_score/confidence 必为 0 到 1 的数字。"
        ).format(
            topic=topic,
            title=paper.get("title", ""),
            year=paper.get("year") or "未知",
            url=paper.get("url", ""),
            abstract=paper.get("abstract", "") or "未获取到摘要",
            context=context or "无",
        )

    def _fallback(self, paper: PaperMetadata, topic: str) -> PaperAnalysis:
        abstract = paper.get("abstract", "")
        overlap = _keyword_overlap(topic, paper.get("title", "") + " " + abstract)
        return {
            "title": paper.get("title", ""),
            "method_category": "待模型分析",
            "research_problem": _first_sentence(abstract) or "摘要缺失，无法可靠判断。",
            "core_method": _first_sentence(abstract) or "摘要缺失，无法可靠提炼。",
            "key_contributions": ["规则兜底未对贡献作事实性推断"],
            "limitations": ["未调用本地微调模型，本条结果仅用于保持流水线可运行"],
            "application_scenarios": [],
            "relevance_score": round(overlap, 2),
            "recommended_use_in_report": "候选工作（需人工复核）",
            "confidence": 0.25,
            "analysis_backend": "rule_based_fallback",
        }


def extract_json(text: str) -> Dict[str, Any]:
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.I)
    primary_error: Optional[json.JSONDecodeError] = None
    try:
        value = json.loads(cleaned)
        if isinstance(value, dict):
            return value
    except json.JSONDecodeError as error:
        primary_error = error
    decoder = json.JSONDecoder()
    for match in re.finditer(r"\{", cleaned):
        try:
            value, _ = decoder.raw_decode(cleaned[match.start() :])
            if isinstance(value, dict):
                return value
        except json.JSONDecodeError:
            continue
    detail = ": {}".format(primary_error) if primary_error else ""
    raise ValueError("Model output does not contain a valid JSON object{}".format(detail))


def _tokenizer_load_kwargs(model_path: str) -> Dict[str, Any]:
    """Bridge tokenizer configs saved by Transformers 5.x into 4.x runtimes."""
    kwargs: Dict[str, Any] = {"trust_remote_code": True}
    config_path = Path(model_path) / "tokenizer_config.json"
    try:
        tokenizer_config = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return kwargs
    if isinstance(tokenizer_config.get("extra_special_tokens"), list):
        # Transformers 4.57 expects a mapping here, while 5.x writes a list.
        # The tokens are already present in tokenizer.json; an empty override
        # prevents the older runtime from calling `.keys()` on that list.
        kwargs["extra_special_tokens"] = {}
    return kwargs


def normalize_analysis(data: Dict[str, Any], title: str) -> PaperAnalysis:
    # 1. Apply field aliases — map training-schema names to canonical names.
    for canonical, aliases in ALIAS_FIELDS.items():
        if canonical not in data:
            for alias in aliases:
                if alias in data:
                    data[canonical] = data.pop(alias)
                    break

    # 2. Fill missing fields with sensible defaults instead of hard-failing.
    _DEFAULTS: Dict[str, Any] = {
        "key_contributions": [],
        "limitations": [],
        "application_scenarios": [],
        "relevance_score": 0.5,
        "confidence": 0.5,
    }
    for field, default in _DEFAULTS.items():
        if field not in data:
            data[field] = default

    # 3. Type normalization — same as before.
    for field in ("key_contributions", "limitations", "application_scenarios"):
        if not isinstance(data[field], list):
            data[field] = [str(data[field])]
    for field in (
        "method_category",
        "research_problem",
        "core_method",
        "recommended_use_in_report",
    ):
        value = data.get(field)
        if value is None:
            data[field] = ""
        elif isinstance(value, list) and all(isinstance(item, str) for item in value):
            data[field] = "；".join(value)
        elif not isinstance(value, str):
            data[field] = str(value)
    data["relevance_score"] = _clamp(data.get("relevance_score"))
    data["confidence"] = _clamp(data.get("confidence"))
    data["title"] = title
    return data  # type: ignore[return-value]


def _clamp(value: Any) -> float:
    try:
        return max(0.0, min(1.0, float(value)))
    except (TypeError, ValueError):
        return 0.0


def _first_sentence(text: str) -> str:
    parts = re.split(r"(?<=[。！？.!?])\s*", text.strip())
    return parts[0][:400] if parts and parts[0] else ""


def _keyword_overlap(query: str, text: str) -> float:
    query_terms = set(re.findall(r"[a-z0-9]{2,}|[\u4e00-\u9fff]{2,}", query.lower()))
    target = text.lower()
    if not query_terms:
        return 0.0
    return min(1.0, sum(term in target for term in query_terms) / len(query_terms))
