from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict

ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = ROOT / "content" / "articles"


class Sentence(BaseModel):
    id: str
    text: str
    translation: str


class Paragraph(BaseModel):
    id: str
    sentences: list[Sentence]


class Annotation(BaseModel):
    id: str
    sentenceId: str
    kind: str
    title: str
    body: str
    example: str | None = None


class ExpansionItem(BaseModel):
    term: str
    pos: str | None = None
    meaningEn: str
    zhHint: str | None = None
    note: str | None = None


class ExpansionGroup(BaseModel):
    kind: str
    title: str
    items: list[ExpansionItem]


class VocabularyEntry(BaseModel):
    id: str
    term: str
    type: str
    pos: str | None = None
    ipa: str | None = None
    surfaceForms: list[str] = []
    meaningInContext: str
    zhHint: str | None = None
    collocation: str | None = None
    example: str | None = None
    sentenceId: str
    isCore: bool = True
    note: str | None = None
    expansionGroups: list[ExpansionGroup] = []


class ReadingCheck(BaseModel):
    id: str
    statement: str
    answer: bool
    evidenceSentenceId: str
    explanation: str


class FillIn(BaseModel):
    id: str
    prompt: str
    answer: str
    acceptedAnswers: list[str]
    wordId: str
    evidenceSentenceId: str
    explanation: str


class ReadingOption(BaseModel):
    label: str
    text: str
    textZh: str | None = None


class QuestionWordCard(BaseModel):
    term: str
    surfaceForms: list[str] = []
    pos: str | None = None
    ipa: str | None = None
    meaningInContext: str
    zhHint: str | None = None
    collocation: str | None = None
    example: str | None = None
    note: str | None = None
    expansionGroups: list[ExpansionGroup] = []


class ReadingQuestion(BaseModel):
    id: str
    number: int | None = None
    stem: str
    stemZh: str | None = None
    options: list[ReadingOption]
    answer: str
    explanation: str
    sourceSentenceIds: list[str] = []
    wordCards: list[QuestionWordCard] = []


class Exercises(BaseModel):
    readingCheck: list[ReadingCheck]
    vocabularyInContext: list[FillIn]
    wordBank: list[str]


class Article(BaseModel):
    model_config = ConfigDict(extra="ignore")

    schemaVersion: int = 1
    id: str
    title: str
    titleZh: str | None = None
    source: str | None = None
    difficulty: str = "CET-6"
    wordCount: int = 0
    tags: list[str] = []
    paragraphs: list[Paragraph]
    annotations: list[Annotation] = []
    vocabulary: list[VocabularyEntry] = []
    readingQuestions: list[ReadingQuestion] = []
    exercises: Exercises


_articles: dict[str, Article] = {}
_errors: list[str] = []
_added_at: dict[str, str] = {}
_serials: dict[str, int] = {}


def _added_timestamp(path: Path) -> str:
    stat = path.stat()
    created = getattr(stat, "st_birthtime", None) or stat.st_ctime or stat.st_mtime
    return datetime.fromtimestamp(created, tz=timezone.utc).isoformat()


def load_all() -> None:
    global _articles, _errors, _added_at, _serials
    loaded: dict[str, Article] = {}
    errors: list[str] = []
    added: dict[str, str] = {}

    if CONTENT_DIR.exists():
        for path in sorted(CONTENT_DIR.glob("*.json")):
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
                article = Article.model_validate(raw)
                if article.id in loaded:
                    errors.append(f"{path.name}: duplicate article id '{article.id}'")
                    continue
                loaded[article.id] = article
                added[article.id] = _added_timestamp(path)
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{path.name}: {exc}")

    ordered = sorted(added.items(), key=lambda item: (item[1], item[0]))
    _articles = loaded
    _errors = errors
    _added_at = added
    _serials = {article_id: index for index, (article_id, _) in enumerate(ordered, start=1)}


def reload() -> None:
    load_all()


def all_articles() -> list[Article]:
    return sorted(
        _articles.values(),
        key=lambda article: (_added_at.get(article.id, ""), article.id),
        reverse=True,
    )


def get_article(article_id: str) -> Article | None:
    return _articles.get(article_id)


def errors() -> list[str]:
    return list(_errors)


def term_key(term: str) -> str:
    return re.sub(r"\s+", " ", term.strip().lower())


def article_summary(article: Article) -> dict[str, Any]:
    return {
        "id": article.id,
        "title": article.title,
        "titleZh": article.titleZh,
        "source": article.source,
        "difficulty": article.difficulty,
        "wordCount": article.wordCount,
        "tags": article.tags,
        "sentenceCount": sum(len(paragraph.sentences) for paragraph in article.paragraphs),
        "vocabularyCount": len(article.vocabulary),
        "annotationCount": len(article.annotations),
        "readingQuestionCount": len(article.readingQuestions),
        "serial": _serials.get(article.id, 0),
        "addedAt": _added_at.get(article.id),
    }


def article_payload(article: Article) -> dict[str, Any]:
    return {
        **article.model_dump(),
        "sentenceCount": sum(len(paragraph.sentences) for paragraph in article.paragraphs),
    }


def aggregate_vocab() -> list[dict[str, Any]]:
    groups: dict[str, dict[str, Any]] = {}

    for article in _articles.values():
        for entry in article.vocabulary:
            key = term_key(entry.term)
            group = groups.get(key)
            if group is None:
                group = {
                    "term_key": key,
                    "term": entry.term,
                    "type": entry.type,
                    "ipa": entry.ipa,
                    "sources": [],
                }
                groups[key] = group

            group["sources"].append(
                {
                    "article_id": article.id,
                    "article_title": article.title,
                    "article_title_zh": article.titleZh,
                    "sentence_id": entry.sentenceId,
                    "meaning_in_context": entry.meaningInContext,
                    "zh_hint": entry.zhHint,
                    "collocation": entry.collocation,
                    "example": entry.example,
                    "note": entry.note,
                    "is_core": entry.isCore,
                    "expansion_groups": [group_item.model_dump() for group_item in entry.expansionGroups],
                }
            )

    return list(groups.values())


load_all()
