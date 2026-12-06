"""Chunked, source-grounded semantic retrieval over published public knowledge articles.

This module retrieves evidence; it does not itself generate or certify an answer.
Private student/application records are deliberately excluded from indexing.
"""
import hashlib
import math
from urllib.parse import urlparse
import httpx
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.models import KnowledgeArticle, KnowledgeChunkEmbedding

API_URL = "https://api.openai.com/v1/embeddings"
CHUNK_CHARS = 1100
CHUNK_OVERLAP = 140
BATCH_SIZE = 48


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def split_chunks(text: str, size: int = CHUNK_CHARS, overlap: int = CHUNK_OVERLAP) -> list[str]:
    clean = " ".join((text or "").split())
    if not clean:
        return []
    chunks = []
    start = 0
    while start < len(clean):
        end = min(len(clean), start + size)
        if end < len(clean):
            boundary = clean.rfind(" ", start + int(size * 0.65), end)
            if boundary > start:
                end = boundary
        piece = clean[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(clean):
            break
        start = max(start + 1, end - overlap)
    return chunks


def _embed(texts: list[str]) -> list[list[float]]:
    if not texts or len(texts) > BATCH_SIZE:
        raise ValueError("Embedding batch must contain 1–48 inputs")
    if not settings.openai_api_key:
        raise RuntimeError("Embedding provider is not configured")
    response = httpx.post(
        API_URL,
        headers={"Authorization": f"Bearer {settings.openai_api_key}"},
        json={"model": settings.openai_embedding_model, "input": texts},
        timeout=httpx.Timeout(30.0, connect=5.0),
    )
    response.raise_for_status()
    payload = response.json()
    data = payload.get("data", [])
    ordered = sorted(data, key=lambda item: item.get("index", -1))
    if len(ordered) != len(texts):
        raise RuntimeError("Embedding provider returned an incomplete batch")
    vectors = [item.get("embedding") for item in ordered]
    if any(not isinstance(v, list) or not v or any(not isinstance(x, (int, float)) or not math.isfinite(x) for x in v) for v in vectors):
        raise RuntimeError("Embedding provider returned an invalid vector")
    dimensions = len(vectors[0])
    if any(len(v) != dimensions for v in vectors):
        raise RuntimeError("Embedding dimensions are inconsistent")
    return vectors


def cosine(a: list[float], b: list[float]) -> float:
    if not a or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    return dot / (na * nb) if na and nb else 0.0


def index_published_articles(db: Session) -> dict:
    articles = db.query(KnowledgeArticle).filter_by(published=True).order_by(KnowledgeArticle.id).all()
    indexed = 0
    unchanged = 0
    for article in articles:
        source = f"{article.title}\n{article.category}\n{article.content}"
        source_hash = _hash(source)
        existing = db.query(KnowledgeChunkEmbedding).filter_by(article_id=article.id, model=settings.openai_embedding_model).order_by(KnowledgeChunkEmbedding.chunk_index).all()
        chunks = split_chunks(source)
        if existing and len(existing) == len(chunks) and all(row.content_sha256 == _hash(chunk) and row.chunk_text == chunk for row, chunk in zip(existing, chunks)):
            unchanged += 1
            continue
        db.query(KnowledgeChunkEmbedding).filter_by(article_id=article.id).delete(synchronize_session=False)
        rows = []
        for offset in range(0, len(chunks), BATCH_SIZE):
            batch = chunks[offset:offset + BATCH_SIZE]
            vectors = _embed(batch)
            for j, (chunk, vector) in enumerate(zip(batch, vectors), start=offset):
                rows.append(KnowledgeChunkEmbedding(article_id=article.id, chunk_index=j, chunk_text=chunk, provider="openai", model=settings.openai_embedding_model, vector=vector, content_sha256=_hash(chunk)))
        db.add_all(rows)
        db.flush()
        indexed += 1
    # Remove vectors for articles that were unpublished or deleted.
    published_ids = [a.id for a in articles]
    stale = db.query(KnowledgeChunkEmbedding)
    if published_ids:
        stale = stale.filter(~KnowledgeChunkEmbedding.article_id.in_(published_ids))
    stale.delete(synchronize_session=False)
    db.commit()
    return {"indexed_articles": indexed, "unchanged_articles": unchanged, "chunks": db.query(KnowledgeChunkEmbedding).filter_by(model=settings.openai_embedding_model).count(), "model": settings.openai_embedding_model, "source_scope": "published knowledge articles only"}


def semantic_search(db: Session, query: str, limit: int = 5) -> dict:
    if not settings.ai_semantic_retrieval_enabled or not settings.openai_api_key:
        return {"enabled": False, "results": [], "reason": "Semantic embeddings are not configured; lexical retrieval remains available."}
    clean_query = " ".join((query or "").split())
    if not clean_query or len(clean_query) > 1000:
        return {"enabled": True, "results": [], "abstain": True, "reason": "Query must contain 1–1000 characters."}
    safe_limit = max(1, min(int(limit), 8))
    rows = db.query(KnowledgeChunkEmbedding).join(KnowledgeArticle).filter(
        KnowledgeArticle.published.is_(True),
        KnowledgeChunkEmbedding.model == settings.openai_embedding_model,
    ).all()
    if not rows:
        return {"enabled": True, "indexed": False, "results": [], "abstain": True, "reason": "No current published knowledge chunks are indexed."}
    # Exclude stale chunks when an article has changed since the last admin indexing run.
    current_hashes = {}
    for article in db.query(KnowledgeArticle).filter_by(published=True).all():
        source = f"{article.title}\n{article.category}\n{article.content}"
        current_hashes[article.id] = {_hash(chunk) for chunk in split_chunks(source)}
    rows = [row for row in rows if row.content_sha256 in current_hashes.get(row.article_id, set())]
    if not rows:
        return {"enabled": True, "indexed": False, "results": [], "abstain": True, "reason": "No current published knowledge chunks are indexed; an administrator must refresh the index."}
    query_vector = _embed([clean_query])[0]
    ranked = sorted(((cosine(query_vector, row.vector), row) for row in rows), key=lambda pair: pair[0], reverse=True)
    # Keep only the best evidence chunk per source article to reduce duplicate citations.
    selected = []
    seen_articles = set()
    for score, row in ranked:
        if row.article_id in seen_articles:
            continue
        seen_articles.add(row.article_id)
        selected.append((score, row))
        if len(selected) >= safe_limit:
            break
    threshold = 0.28
    results = []
    for score, row in selected:
        if score < threshold:
            continue
        results.append({
            "title": row.article.title,
            "category": row.article.category,
            "evidence": row.chunk_text,
            "similarity": round(score, 5),
            "citation": {"type": "knowledge_article", "slug": row.article.slug, "article_id": row.article_id, "chunk_index": row.chunk_index, "updated_at": row.article.updated_at.isoformat()},
        })
    return {"enabled": True, "indexed": True, "model": settings.openai_embedding_model, "retrieval": "chunked_cosine_similarity", "threshold": threshold, "abstain": not results, "results": results, "notice": "Retrieved evidence is not proof of factual correctness. Cite sources and defer when evidence is insufficient."}
