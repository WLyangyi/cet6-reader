from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_DIR = ROOT / "content" / "essay-samples"


class SampleSentence(BaseModel):
    """范文的一句话：英文、中文译文、以及它在模板里的出处。"""

    id: str
    en: str
    zh: str
    source: str
    note: str | None = None


class SampleParagraph(BaseModel):
    """范文的一个段落，与模板三段式对应。"""

    id: str
    name: str
    role: str  # intro | body | ending
    sentences: list[SampleSentence]


class EssaySample(BaseModel):
    model_config = ConfigDict(extra="ignore")

    schemaVersion: int = 1
    id: str
    category: str = "六级预测"
    title: str
    topic: str
    directions: str
    directionsZh: str
    givenSentence: str
    givenSentenceZh: str
    source: str | None = None
    templateId: str | None = None
    wordCount: int
    wordRange: str = "150–200 词"
    optionsUsed: list[str] = []
    paragraphs: list[SampleParagraph] = []
    fullText: str
    notes: list[str] = []


_samples: dict[str, EssaySample] = {}
_errors: list[str] = []
_added_at: dict[str, str] = {}


def _added_timestamp(path: Path) -> str:
    stat = path.stat()
    created = getattr(stat, "st_birthtime", None) or stat.st_ctime or stat.st_mtime
    return datetime.fromtimestamp(created, tz=timezone.utc).isoformat()


def load_all() -> None:
    global _samples, _errors, _added_at
    loaded: dict[str, EssaySample] = {}
    errors: list[str] = []
    added: dict[str, str] = {}

    if SAMPLE_DIR.exists():
        for path in sorted(SAMPLE_DIR.glob("*.json")):
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
                sample = EssaySample.model_validate(raw)
                if sample.id in loaded:
                    errors.append(f"{path.name}: duplicate essay sample id '{sample.id}'")
                    continue
                loaded[sample.id] = sample
                added[sample.id] = _added_timestamp(path)
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{path.name}: {exc}")

    _samples = loaded
    _errors = errors
    _added_at = added


def reload() -> None:
    load_all()


def all_samples() -> list[EssaySample]:
    return sorted(_samples.values(), key=lambda sample: sample.id)


def get_sample(sample_id: str) -> EssaySample | None:
    return _samples.get(sample_id)


def errors() -> list[str]:
    return list(_errors)


def sample_summary(sample: EssaySample) -> dict[str, Any]:
    return {
        "id": sample.id,
        "category": sample.category,
        "title": sample.title,
        "topic": sample.topic,
        "source": sample.source,
        "templateId": sample.templateId,
        "wordCount": sample.wordCount,
        "wordRange": sample.wordRange,
        "optionsUsed": sample.optionsUsed,
        "paragraphCount": len(sample.paragraphs),
        "sentenceCount": sum(len(p.sentences) for p in sample.paragraphs),
        "addedAt": _added_at.get(sample.id),
    }


def sample_payload(sample: EssaySample) -> dict[str, Any]:
    return sample.model_dump()


load_all()
