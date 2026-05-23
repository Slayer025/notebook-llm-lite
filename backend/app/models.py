from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    Index
)
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector

from .database import Base

# =========================================================
# DOCUMENT TABLE
# =========================================================

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False, index=True)  # original uploaded filename
    file_size = Column(Integer, nullable=True)             # optional field for future use
    content_type = Column(String, nullable=True)           # optional field for future use

    uploaded_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # relationship to document chunks
    chunks = relationship(
        "DocumentChunk",
        back_populates="document",
        cascade="all, delete-orphan"
    )


# =========================================================
# DOCUMENT CHUNKS TABLE
# =========================================================

class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)

    # foreign key to parent document
    document_id = Column(
        Integer,
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    filename = Column(String, nullable=False, index=True)  # duplicated for easier querying/debugging
    chunk_index = Column(Integer, nullable=False)          # index within document
    page_number = Column(Integer, nullable=True)           # optional page number
    content = Column(Text, nullable=False)                # chunk text
    embedding = Column(Vector(384), nullable=False)       # vector embedding

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # relationship back to document
    document = relationship(
        "Document",
        back_populates="chunks"
    )

    # =====================================================
    # INDEXES
    # =====================================================

    __table_args__ = (
        Index("idx_document_chunk_order", "document_id", "chunk_index"),
        Index("idx_document_filename", "filename"),
    )