from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict

ROOT = Path(__file__).resolve().parent.parent
ESSAY_DIR = ROOT / "content" / "essays"


class UpgradeNote(BaseModel):
    """一处「原表达 → 升级表达」的对照与理由。"""

    original: str
    upgraded: str
    note: str


class EssayOption(BaseModel):
    """论证段的一条备选论据（第二段五选三）。"""

    id: str
    label: str
    connective: str
    original: str
    upgraded: str
    upgrades: list[UpgradeNote] = []
    note: str | None = None


class EssaySection(BaseModel):
    """模板的一个段落。"""

    id: str
    name: str
    role: str  # intro | body | ending
    hint: str = ""
    template: str
    original: str | None = None
    upgrades: list[UpgradeNote] = []
    options: list[EssayOption] = []
    tips: list[str] = []


class Placeholder(BaseModel):
    """模板里的可替换槽位，带填法示例。"""

    token: str
    meaning: str
    examples: list[str] = []


class UpgradeEntry(BaseModel):
    """词汇 / 句式升级表的一行。"""

    original: str
    upgraded: str
    note: str = ""


class Essay(BaseModel):
    model_config = ConfigDict(extra="ignore")

    schemaVersion: int = 1
    id: str
    category: str = "六级作文"
    title: str
    pattern: str
    summary: str
    source: str | None = None
    wordRange: str | None = None
    keyword: str = ""
    sections: list[EssaySection] = []
    placeholders: list[Placeholder] = []
    vocabUpgrades: list[UpgradeEntry] = []
    patternUpgrades: list[UpgradeEntry] = []
    sampleEssay: str = ""
    notes: list[str] = []


_essays: dict[str, Essay] = {}
_errors: list[str] = []
_added_at: dict[str, str] = {}


def _added_timestamp(path: Path) -> str:
    stat = path.stat()
    created = getattr(stat, "st_birthtime", None) or stat.st_ctime or stat.st_mtime
    return datetime.fromtimestamp(created, tz=timezone.utc).isoformat()


def load_all() -> None:
    global _essays, _errors, _added_at
    loaded: dict[str, Essay] = {}
    errors: list[str] = []
    added: dict[str, str] = {}

    if ESSAY_DIR.exists():
        for path in sorted(ESSAY_DIR.glob("*.json")):
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
                essay = Essay.model_validate(raw)
                if essay.id in loaded:
                    errors.append(f"{path.name}: duplicate essay id '{essay.id}'")
                    continue
                loaded[essay.id] = essay
                added[essay.id] = _added_timestamp(path)
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{path.name}: {exc}")

    _essays = loaded
    _errors = errors
    _added_at = added


def reload() -> None:
    load_all()


def all_essays() -> list[Essay]:
    return sorted(_essays.values(), key=lambda essay: essay.id)


def get_essay(essay_id: str) -> Essay | None:
    return _essays.get(essay_id)


def errors() -> list[str]:
    return list(_errors)


def essay_summary(essay: Essay) -> dict[str, Any]:
    return {
        "id": essay.id,
        "category": essay.category,
        "title": essay.title,
        "pattern": essay.pattern,
        "summary": essay.summary,
        "wordRange": essay.wordRange,
        "keyword": essay.keyword,
        "sectionCount": len(essay.sections),
        "optionCount": sum(len(section.options) for section in essay.sections),
        "placeholderCount": len(essay.placeholders),
        "addedAt": _added_at.get(essay.id),
    }


def essay_payload(essay: Essay) -> dict[str, Any]:
    return essay.model_dump()


load_all()
