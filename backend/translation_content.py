from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict

from .content import ExpansionGroup, term_key

ROOT = Path(__file__).resolve().parent.parent
TRANSLATION_DIR = ROOT / "content" / "translations"
WORDLIST_PATH = ROOT / "content" / "cet6_highfreq.json"


class TranslationWordCard(BaseModel):
    """题内知识卡片。词表只用于预填与打标，不是准入门槛。"""

    term: str
    pos: str | None = None
    ipa: str | None = None
    surfaceForms: list[str] = []
    meaningInContext: str
    zhHint: str | None = None
    collocation: str | None = None
    example: str | None = None
    note: str | None = None
    # highfreq | extended | difficult | confusable
    tier: str = "extended"
    frequency: int | None = None
    expansionGroups: list[ExpansionGroup] = []


class BreakdownStep(BaseModel):
    chunk: str
    en: str | None = None
    note: str | None = None


class ExampleSentence(BaseModel):
    id: str
    zh: str
    reference: str
    focus: str | None = None
    note: str | None = None
    wordCards: list[TranslationWordCard] = []


class TranslationExample(BaseModel):
    id: str
    title: str | None = None
    sourceZh: str | None = None
    image: str | None = None
    sentences: list[ExampleSentence]
    breakdown: list[BreakdownStep] = []
    pitfalls: list[str] = []
    tags: list[str] = []


class TranslationTopic(BaseModel):
    model_config = ConfigDict(extra="ignore")

    schemaVersion: int = 1
    id: str
    category: str = "未分类"
    title: str
    pattern: str | None = None
    image: str | None = None
    rule: str
    pitfalls: list[str] = []
    examples: list[TranslationExample] = []


_topics: dict[str, TranslationTopic] = {}
_errors: list[str] = []
_added_at: dict[str, str] = {}
_wordlist: dict[str, dict[str, Any]] = {}


def _added_timestamp(path: Path) -> str:
    stat = path.stat()
    created = getattr(stat, "st_birthtime", None) or stat.st_ctime or stat.st_mtime
    return datetime.fromtimestamp(created, tz=timezone.utc).isoformat()


def _load_wordlist() -> dict[str, dict[str, Any]]:
    if not WORDLIST_PATH.exists():
        return {}
    try:
        raw = json.loads(WORDLIST_PATH.read_text(encoding="utf-8"))
        return {term_key(item["term"]): item for item in raw.get("items", [])}
    except Exception:  # noqa: BLE001
        return {}


def _enrich_card(card: TranslationWordCard) -> None:
    """命中高频词表时补中文注释、常见搭配、词频；未命中的扩展词照常保留。"""
    hit = _wordlist.get(term_key(card.term))
    if hit is None:
        return
    if card.tier == "extended":
        card.tier = "highfreq"
    if not card.zhHint:
        card.zhHint = hit.get("zhHint") or None
    if not card.collocation:
        card.collocation = hit.get("collocation") or None
    if card.frequency is None:
        card.frequency = hit.get("occurrences")


def load_all() -> None:
    global _topics, _errors, _added_at, _wordlist
    loaded: dict[str, TranslationTopic] = {}
    errors: list[str] = []
    added: dict[str, str] = {}
    _wordlist = _load_wordlist()

    if TRANSLATION_DIR.exists():
        for path in sorted(TRANSLATION_DIR.glob("*.json")):
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
                topic = TranslationTopic.model_validate(raw)
                if topic.id in loaded:
                    errors.append(f"{path.name}: duplicate topic id '{topic.id}'")
                    continue
                for example in topic.examples:
                    for sentence in example.sentences:
                        for card in sentence.wordCards:
                            _enrich_card(card)
                loaded[topic.id] = topic
                added[topic.id] = _added_timestamp(path)
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{path.name}: {exc}")

    _topics = loaded
    _errors = errors
    _added_at = added


def reload() -> None:
    load_all()


def all_topics() -> list[TranslationTopic]:
    # 课件知识点按编号 kp01..kpNN 顺序展示，不用文件创建时间倒序
    return sorted(_topics.values(), key=lambda topic: topic.id)


def get_topic(topic_id: str) -> TranslationTopic | None:
    return _topics.get(topic_id)


def errors() -> list[str]:
    return list(_errors)


def topic_summary(topic: TranslationTopic) -> dict[str, Any]:
    card_count = sum(
        len(sentence.wordCards)
        for example in topic.examples
        for sentence in example.sentences
    )
    return {
        "id": topic.id,
        "category": topic.category,
        "title": topic.title,
        "pattern": topic.pattern,
        "rule": topic.rule,
        "pitfallCount": len(topic.pitfalls),
        "exampleCount": len(topic.examples),
        "wordCardCount": card_count,
        "addedAt": _added_at.get(topic.id),
    }


def topic_payload(topic: TranslationTopic) -> dict[str, Any]:
    return topic.model_dump()


def aggregate_vocab() -> list[dict[str, Any]]:
    """把翻译题词卡聚成与文章词汇同形的词条，供词汇本 / 复习队列合并使用。"""
    groups: dict[str, dict[str, Any]] = {}

    for topic in _topics.values():
        for example in topic.examples:
            for sentence in example.sentences:
                for card in sentence.wordCards:
                    key = term_key(card.term)
                    group = groups.get(key)
                    if group is None:
                        group = {
                            "term_key": key,
                            "term": card.term,
                            "type": "word",
                            "ipa": card.ipa,
                            "sources": [],
                        }
                        groups[key] = group

                    group["sources"].append(
                        {
                            "origin": "translation",
                            "topic_id": topic.id,
                            "topic_title": topic.title,
                            "category": topic.category,
                            "example_id": example.id,
                            "example_title": example.title,
                            "source_zh": sentence.zh,
                            "reference": sentence.reference,
                            "tier": card.tier,
                            "frequency": card.frequency,
                            # 兼容既有 VocabSource / ReviewItem 字段
                            "article_id": topic.id,
                            "article_title": topic.title,
                            "article_title_zh": None,
                            "sentence_id": sentence.id,
                            "meaning_in_context": card.meaningInContext,
                            "zh_hint": card.zhHint,
                            "collocation": card.collocation,
                            "example": card.example,
                            "note": card.note,
                            "is_core": True,
                            "expansion_groups": [
                                item.model_dump() for item in card.expansionGroups
                            ],
                        }
                    )

    return list(groups.values())


load_all()
