from fastapi import APIRouter, HTTPException

from app.schemas.chat_schema import (
    ChatRequest,
    ChatResponse,
    SourceMatch
)

from app.services.vector_search import search_documents
from app.services.llm import ask_llm

router = APIRouter()

# =========================================================
# SETTINGS
# =========================================================

MAX_CONTEXT_CHARS = 6000
MAX_MATCHES_RETURNED = 5
MIN_RETRIEVAL_RESULTS = 1


# =========================================================
# CONTEXT BUILDER
# =========================================================

def build_context(docs: list) -> str:
    """
    Build structured retrieval context for the LLM.
    """

    context_parts = []
    current_size = 0

    for index, doc in enumerate(docs):

        filename = doc.get("filename", "Unknown")
        page_number = doc.get("page_number")
        distance = round(doc.get("distance", 0.0), 4)
        content = (doc.get("content") or "").strip()

        if not content:
            continue

        page_label = (
            f"Page {page_number}"
            if page_number is not None
            else "Page Unknown"
        )

        chunk = f"""
[SOURCE {index + 1}]

Document: {filename}
Location: {page_label}
Similarity: {distance}

Content:
{content}
"""

        if current_size + len(chunk) > MAX_CONTEXT_CHARS:
            break

        context_parts.append(chunk)
        current_size += len(chunk)

    return "\n\n---------------------\n\n".join(context_parts)


# =========================================================
# CHAT ENDPOINT
# =========================================================

@router.post("/chat", response_model=ChatResponse)
async def chat(data: ChatRequest):

    try:

        # =====================================================
        # VALIDATE QUESTION
        # =====================================================

        question = (data.question or "").strip()

        if not question:
            raise HTTPException(
                status_code=400,
                detail="Question cannot be empty"
            )

        # =====================================================
        # VECTOR SEARCH
        # =====================================================

        docs = search_documents(question)

        if not docs or len(docs) < MIN_RETRIEVAL_RESULTS:

            return ChatResponse(
                answer="The information was not found in the uploaded documents.",
                sources=[],
                matches=[]
            )

        # =====================================================
        # BUILD CONTEXT
        # =====================================================

        context = build_context(docs)

        if not context.strip():

            return ChatResponse(
                answer="The information was not found in the uploaded documents.",
                sources=[],
                matches=[]
            )

        # =====================================================
        # FINAL PROMPT (CLEAN SINGLE INPUT)
        # =====================================================

        final_prompt = f"""
=====================
CONTEXT
=====================

{context}

=====================
QUESTION
=====================

{question}
""".strip()

        # =====================================================
        # CALL LLM (FIXED)
        # =====================================================

        answer = ask_llm(final_prompt)

        if not answer or not answer.strip():

            answer = (
                "I could not generate a valid answer "
                "from the uploaded documents."
            )

        # =====================================================
        # SOURCES
        # =====================================================

        unique_sources = sorted(
            {doc.get("filename", "Unknown") for doc in docs}
        )

        # =====================================================
        # MATCHES
        # =====================================================

        matches = [
            SourceMatch(
                id=doc["id"],
                filename=doc["filename"],
                page_number=doc.get("page_number"),
                chunk_index=doc.get("chunk_index"),
                content=doc["content"],
                distance=doc["distance"]
            )
            for doc in docs[:MAX_MATCHES_RETURNED]
        ]

        # =====================================================
        # RESPONSE
        # =====================================================

        return ChatResponse(
            answer=answer,
            sources=unique_sources,
            matches=matches
        )

    except HTTPException:
        raise

    except Exception as e:

        print(f"[CHAT ERROR]: {e}")

        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )