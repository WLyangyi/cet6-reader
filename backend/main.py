from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import content, db, essay_content, essay_sample_content, translation_content


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init_db()
    content.reload()
    translation_content.reload()
    essay_content.reload()
    essay_sample_content.reload()
    yield


app = FastAPI(title="CET-6 Reader", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    # 手机通过局域网 IP 访问时放开来源；仅本地使用时也无副作用。
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def no_cache_shell(request, call_next):
    response = await call_next(request)
    if request.url.path in ("/", "/index.html"):
        response.headers["Cache-Control"] = "no-store, max-age=0"
    return response


class ProgressIn(BaseModel):
    last_sentence_id: str | None = None
    viewed_count: int = Field(default=0, ge=0)
    viewed_ids: list[str] = []


class ScoreIn(BaseModel):
    correct: int = Field(ge=0)
    total: int = Field(default=10, ge=1)


class VocabStateIn(BaseModel):
    term_key: str
    starred: bool | None = None
    mastered: bool | None = None


class ReviewIn(BaseModel):
    term_key: str
    result: bool


class ImportIn(BaseModel):
    version: int = 1
    state: dict[str, Any]


def _empty_vocab_state(term_key: str) -> dict[str, Any]:
    return {
        "term_key": term_key,
        "starred": False,
        "mastered": False,
        "seen_count": 0,
        "correct_count": 0,
        "last_seen_at": None,
    }


def _require_article(article_id: str):
    article = content.get_article(article_id)
    if article is None:
        raise HTTPException(status_code=404, detail=f"Article '{article_id}' not found")
    return article


def _require_topic(topic_id: str):
    topic = translation_content.get_topic(topic_id)
    if topic is None:
        raise HTTPException(status_code=404, detail=f"Translation topic '{topic_id}' not found")
    return topic


def _require_essay(essay_id: str):
    essay = essay_content.get_essay(essay_id)
    if essay is None:
        raise HTTPException(status_code=404, detail=f"Essay '{essay_id}' not found")
    return essay


def _require_essay_sample(sample_id: str):
    sample = essay_sample_content.get_sample(sample_id)
    if sample is None:
        raise HTTPException(status_code=404, detail=f"Essay sample '{sample_id}' not found")
    return sample


def _all_vocab() -> list[dict[str, Any]]:
    """文章词汇与翻译题词卡合并，共享同一套星标 / 掌握 / 复习状态。"""
    groups: dict[str, dict[str, Any]] = {}
    for item in content.aggregate_vocab():
        groups[item["term_key"]] = item
    for item in translation_content.aggregate_vocab():
        key = item["term_key"]
        if key in groups:
            groups[key]["sources"].extend(item["sources"])
        else:
            groups[key] = item
    return list(groups.values())


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {
        "ok": True,
        "articles": len(content.all_articles()),
        "content_errors": content.errors(),
        "translations": len(translation_content.all_topics()),
        "translation_errors": translation_content.errors(),
        "essays": len(essay_content.all_essays()),
        "essay_errors": essay_content.errors(),
        "essaySamples": len(essay_sample_content.all_samples()),
        "essay_sample_errors": essay_sample_content.errors(),
    }


@app.get("/api/articles")
def list_articles() -> dict[str, Any]:
    scores = db.get_scores()
    items = []
    for article in content.all_articles():
        summary = content.article_summary(article)
        summary["score"] = scores.get(
            article.id,
            {"article_id": article.id, "best_correct": 0, "best_total": 10, "attempts": 0, "updated_at": None},
        )
        summary["progress"] = db.get_progress(article.id)
        items.append(summary)
    return {"items": items, "errors": content.errors()}


@app.post("/api/articles/reload")
def reload_articles() -> dict[str, Any]:
    content.reload()
    translation_content.reload()
    essay_content.reload()
    essay_sample_content.reload()
    return {
        "ok": True,
        "errors": content.errors(),
        "translation_errors": translation_content.errors(),
        "essay_errors": essay_content.errors(),
        "essay_sample_errors": essay_sample_content.errors(),
        "count": len(content.all_articles()),
        "translation_count": len(translation_content.all_topics()),
        "essay_count": len(essay_content.all_essays()),
        "essay_sample_count": len(essay_sample_content.all_samples()),
    }


@app.get("/api/translations")
def list_translations() -> dict[str, Any]:
    return {
        "items": [translation_content.topic_summary(topic) for topic in translation_content.all_topics()],
        "errors": translation_content.errors(),
    }


@app.get("/api/translations/{topic_id}")
def get_translation_topic(topic_id: str) -> dict[str, Any]:
    topic = _require_topic(topic_id)
    states = db.get_vocab_states()
    keys = {
        content.term_key(card.term)
        for example in topic.examples
        for sentence in example.sentences
        for card in sentence.wordCards
    }
    return {
        "topic": translation_content.topic_payload(topic),
        "vocabState": {key: states.get(key, _empty_vocab_state(key)) for key in keys},
    }


@app.get("/api/essays")
def list_essays() -> dict[str, Any]:
    return {
        "items": [essay_content.essay_summary(essay) for essay in essay_content.all_essays()],
        "errors": essay_content.errors(),
    }


@app.get("/api/essays/{essay_id}")
def get_essay(essay_id: str) -> dict[str, Any]:
    return essay_content.essay_payload(_require_essay(essay_id))


@app.get("/api/essay-samples")
def list_essay_samples() -> dict[str, Any]:
    return {
        "items": [
            essay_sample_content.sample_summary(sample)
            for sample in essay_sample_content.all_samples()
        ],
        "errors": essay_sample_content.errors(),
    }


@app.get("/api/essay-samples/{sample_id}")
def get_essay_sample(sample_id: str) -> dict[str, Any]:
    return essay_sample_content.sample_payload(_require_essay_sample(sample_id))


@app.get("/api/articles/{article_id}")
def get_article(article_id: str) -> dict[str, Any]:
    article = _require_article(article_id)
    payload = content.article_payload(article)
    payload["progress"] = db.get_progress(article_id)
    payload["score"] = db.get_score(article_id)

    states = db.get_vocab_states()
    vocab_state: dict[str, Any] = {}
    for entry in article.vocabulary:
        key = content.term_key(entry.term)
        vocab_state[key] = states.get(key, _empty_vocab_state(key))
    payload["vocabState"] = vocab_state
    return payload


@app.get("/api/progress/{article_id}")
def get_progress(article_id: str) -> dict[str, Any]:
    _require_article(article_id)
    return db.get_progress(article_id)


@app.put("/api/progress/{article_id}")
def put_progress(article_id: str, body: ProgressIn) -> dict[str, Any]:
    _require_article(article_id)
    return db.save_progress(article_id, body.last_sentence_id, body.viewed_count, body.viewed_ids)


@app.get("/api/scores/{article_id}")
def get_score(article_id: str) -> dict[str, Any]:
    _require_article(article_id)
    return db.get_score(article_id)


@app.post("/api/scores/{article_id}")
def post_score(article_id: str, body: ScoreIn) -> dict[str, Any]:
    _require_article(article_id)
    correct = min(body.correct, body.total)
    return db.save_score(article_id, correct, body.total)


@app.get("/api/vocab")
def list_vocab() -> dict[str, Any]:
    items = _all_vocab()
    states = db.get_vocab_states()
    for item in items:
        item["state"] = states.get(item["term_key"], _empty_vocab_state(item["term_key"]))
    return {"items": items}


@app.put("/api/vocab")
def put_vocab(body: VocabStateIn) -> dict[str, Any]:
    key = content.term_key(body.term_key)
    known = {item["term_key"] for item in _all_vocab()}
    if key not in known:
        raise HTTPException(status_code=404, detail=f"Vocabulary term '{body.term_key}' not found")
    return db.set_vocab_state(key, starred=body.starred, mastered=body.mastered)


@app.get("/api/review")
def get_review(limit: int = Query(default=15, ge=1, le=50)) -> dict[str, Any]:
    items = _all_vocab()
    states = db.get_vocab_states()
    # 句子 id 在不同文章里会重复（s1、s2...），必须按 (article_id, sentence_id) 定位。
    sentences: dict[tuple[str, str], dict[str, Any]] = {}
    for article in content.all_articles():
        for paragraph in article.paragraphs:
            for sentence in paragraph.sentences:
                sentences[(article.id, sentence.id)] = {
                    "text": sentence.text,
                    "translation": sentence.translation,
                }
        # 题目选项里的词卡用 question id 作为 sentenceId，这里也建一份上下文
        for question in article.readingQuestions:
            text = " ".join([question.stem, *(option.text for option in question.options)])
            sentences[(article.id, question.id)] = {
                "text": text,
                "translation": question.stemZh or "",
            }
    candidates = []
    for item in items:
        state = states.get(item["term_key"], _empty_vocab_state(item["term_key"]))
        if state["mastered"]:
            continue
        source = item["sources"][0]
        origin = source.get("origin", "article")
        sentence = sentences.get((source["article_id"], source.get("sentence_id", "")), {})
        candidates.append(
            {
                "term_key": item["term_key"],
                "term": item["term"],
                "type": item["type"],
                "ipa": item["ipa"],
                "meaning_in_context": source["meaning_in_context"],
                "zh_hint": source["zh_hint"],
                "article_id": source["article_id"],
                "article_title": source["article_title"],
                "article_title_zh": source.get("article_title_zh"),
                "origin": origin,
                "sentence_id": source.get("sentence_id"),
                "sentence_text": source.get("reference") if origin == "translation" else sentence.get("text"),
                "sentence_zh": source.get("source_zh") if origin == "translation" else sentence.get("translation"),
                "topic_id": source.get("topic_id"),
                "example_id": source.get("example_id"),
                "starred": state["starred"],
                "last_seen_at": state["last_seen_at"],
            }
        )

    # 未复习过的词用稳定散列打散，避免翻译题词卡永远排在文章词之后轮不到复习
    from hashlib import md5

    candidates.sort(
        key=lambda item: (
            0 if item["starred"] else 1,
            item["last_seen_at"] or "",
            md5(item["term_key"].encode("utf-8")).hexdigest(),
        )
    )
    return {"items": candidates[:limit], "total": len(candidates)}


@app.post("/api/review")
def post_review(body: ReviewIn) -> dict[str, Any]:
    key = content.term_key(body.term_key)
    known = {item["term_key"] for item in _all_vocab()}
    if key not in known:
        raise HTTPException(status_code=404, detail=f"Vocabulary term '{body.term_key}' not found")
    return db.record_review(key, body.result)


@app.get("/api/export")
def export_state() -> dict[str, Any]:
    return {
        "version": 1,
        "exported_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "state": db.export_state(),
    }


@app.post("/api/import")
def import_state(body: ImportIn) -> dict[str, Any]:
    state = body.state
    for key in ("progress", "scores", "vocab_state", "review_log"):
        if key in state and not isinstance(state[key], list):
            raise HTTPException(status_code=400, detail=f"'{key}' must be a list")
    db.import_state(state)
    return {"ok": True}


dist_dir = content.ROOT / "frontend" / "dist"
if dist_dir.exists():
    app.mount("/", StaticFiles(directory=dist_dir, html=True), name="frontend")
else:

    @app.get("/")
    def frontend_placeholder() -> JSONResponse:
        return JSONResponse(
            {
                "message": "前端尚未构建。开发时运行 npm run dev，生产构建后重启 start.bat。",
                "api": "/api/health",
            }
        )
