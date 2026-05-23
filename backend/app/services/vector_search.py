from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.services.embeddings import generate_embedding


# =========================================================
# SETTINGS
# =========================================================

INITIAL_RETRIEVAL_LIMIT = 15
FINAL_RESULTS = 5

SIMILARITY_THRESHOLD = 0.70

DEDUP_PREVIEW_LENGTH = 200
MIN_CONTENT_LENGTH = 80


# =========================================================
# DEDUPLICATION
# =========================================================

def deduplicate_results(results: list) -> list:
    """
    Removes near-duplicate chunks.
    """

    seen = set()
    unique = []

    for r in results:

        content = (r.get("content") or "").strip().lower()

        key = content[:DEDUP_PREVIEW_LENGTH]

        if key not in seen:
            seen.add(key)
            unique.append(r)

    return unique


# =========================================================
# FILTERING
# =========================================================

def filter_results(results: list) -> list:
    """
    Remove weak or noisy retrievals.
    """

    filtered = []

    for r in results:

        content = (r.get("content") or "").strip()

        distance = r.get("distance", 1.0)

        # ---------------------------------------------
        # similarity threshold
        # ---------------------------------------------

        if distance > SIMILARITY_THRESHOLD:
            continue

        # ---------------------------------------------
        # noisy/tiny chunks
        # ---------------------------------------------

        if len(content) < MIN_CONTENT_LENGTH:
            continue

        filtered.append(r)

    return filtered


# =========================================================
# RANKING
# =========================================================

def rerank_results(results: list) -> list:
    """
    Lightweight reranking.

    Combines:
    - semantic similarity
    - chunk richness
    """

    for r in results:

        content_length = len(r["content"])

        # Normalize content bonus
        length_bonus = min(content_length / 500, 1.0)

        # Lower distance is better
        similarity_score = 1 - r["distance"]

        # Final weighted score
        r["score"] = (
            similarity_score * 0.85
            + length_bonus * 0.15
        )

    return sorted(
        results,
        key=lambda x: x["score"],
        reverse=True
    )


# =========================================================
# MAIN VECTOR SEARCH
# =========================================================

def search_documents(query: str) -> list:
    """
    Production-grade semantic retrieval using pgvector.
    """

    db: Session = SessionLocal()

    try:
        # -------------------------------------------------
        # Generate query embedding
        # -------------------------------------------------

        embedding = generate_embedding(query)

        if not embedding:
            return []

        # -------------------------------------------------
        # VECTOR SEARCH
        # -------------------------------------------------

        sql = text("""
            SELECT
                id,
                document_id,
                filename,
                chunk_index,
                page_number,
                content,
                embedding <=> CAST(:embedding AS vector) AS distance
            FROM document_chunks
            ORDER BY distance ASC
            LIMIT :limit
        """)

        result = db.execute(
            sql,
            {
                "embedding": embedding,
                "limit": INITIAL_RETRIEVAL_LIMIT
            }
        )

        # -------------------------------------------------
        # COLLECT RESULTS
        # -------------------------------------------------

        docs = []

        for row in result:

            docs.append({
                "id": row.id,
                "document_id": row.document_id,
                "filename": row.filename,
                "chunk_index": row.chunk_index,
                "page_number": row.page_number,
                "content": row.content,
                "distance": float(row.distance)
            })

        if not docs:
            return []

        # -------------------------------------------------
        # FILTER LOW QUALITY RESULTS
        # -------------------------------------------------

        docs = filter_results(docs)

        if not docs:
            return []

        # -------------------------------------------------
        # REMOVE DUPLICATES
        # -------------------------------------------------

        docs = deduplicate_results(docs)

        # -------------------------------------------------
        # LIGHTWEIGHT RERANKING
        # -------------------------------------------------

        docs = rerank_results(docs)

        # -------------------------------------------------
        # FINAL TOP-K
        # -------------------------------------------------

        docs = docs[:FINAL_RESULTS]

        return docs

    except SQLAlchemyError as e:

        print(f"[Vector Search DB Error]: {e}")

        return []

    except Exception as e:

        print(f"[Vector Search Error]: {e}")

        return []

    finally:
        db.close()