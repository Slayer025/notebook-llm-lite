from pydantic import BaseModel, Field
from typing import List, Optional


# =========================================================
# REQUEST
# =========================================================

class ChatRequest(BaseModel):

    question: str = Field(
        ...,
        min_length=2,
        max_length=5000
    )


# =========================================================
# SOURCE MATCH
# =========================================================

class SourceMatch(BaseModel):

    id: int

    filename: str

    page_number: Optional[int] = None

    chunk_index: Optional[int] = None

    content: str

    distance: float


# =========================================================
# RESPONSE
# =========================================================

class ChatResponse(BaseModel):

    answer: str

    sources: List[str]

    matches: List[SourceMatch]