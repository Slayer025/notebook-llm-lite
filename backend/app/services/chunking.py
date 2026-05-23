import re
from typing import List


# =========================================================
# CLEANING
# =========================================================

def clean_text(text: str) -> str:
    """
    Normalize OCR/PDF text while preserving structure.
    """

    if not text:
        return ""

    # Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove tabs
    text = text.replace("\t", " ")

    # Remove excessive spaces
    text = re.sub(r"[ ]{2,}", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


# =========================================================
# SENTENCE SPLITTING
# =========================================================

def split_into_sentences(text: str) -> List[str]:
    """
    Lightweight sentence splitter.

    Keeps punctuation attached.
    Handles common PDF formatting better.
    """

    if not text:
        return []

    sentences = re.split(
        r'(?<=[.!?])\s+(?=[A-Z0-9])',
        text
    )

    return [
        s.strip()
        for s in sentences
        if s.strip()
    ]


# =========================================================
# PARAGRAPH SPLITTING
# =========================================================

def split_into_paragraphs(text: str) -> List[str]:
    """
    Preserve semantic paragraph boundaries.
    """

    paragraphs = text.split("\n\n")

    return [
        p.strip()
        for p in paragraphs
        if p.strip()
    ]


# =========================================================
# CHUNKING
# =========================================================

def chunk_text(
    text: str,
    chunk_size: int = 500,
    overlap_sentences: int = 2,
    min_chunk_size: int = 80
) -> List[str]:
    """
    Production-grade semantic chunking.

    Features:
    - paragraph-aware
    - sentence-aware
    - overlap support
    - avoids broken semantic boundaries
    - stable embedding quality
    """

    text = clean_text(text)

    if not text:
        return []

    paragraphs = split_into_paragraphs(text)

    chunks = []

    current_sentences = []
    current_length = 0

    for paragraph in paragraphs:

        sentences = split_into_sentences(paragraph)

        for sentence in sentences:

            sentence = sentence.strip()

            if not sentence:
                continue

            sentence_length = len(sentence)

            # =====================================================
            # HANDLE MASSIVE SENTENCES
            # =====================================================

            if sentence_length > chunk_size:

                # finalize current chunk first
                if current_sentences:

                    chunk = " ".join(current_sentences).strip()

                    if len(chunk) >= min_chunk_size:
                        chunks.append(chunk)

                # split giant sentence safely
                large_parts = [
                    sentence[i:i + chunk_size]
                    for i in range(0, len(sentence), chunk_size)
                ]

                chunks.extend(large_parts)

                current_sentences = []
                current_length = 0

                continue

            # =====================================================
            # FINALIZE CHUNK
            # =====================================================

            if current_length + sentence_length > chunk_size:

                chunk = " ".join(current_sentences).strip()

                if len(chunk) >= min_chunk_size:
                    chunks.append(chunk)

                # =================================================
                # OVERLAP
                # =================================================

                overlap = current_sentences[-overlap_sentences:]

                current_sentences = overlap + [sentence]

                current_length = sum(
                    len(s) for s in current_sentences
                )

            else:

                current_sentences.append(sentence)

                current_length += sentence_length

        # =========================================================
        # PARAGRAPH BOUNDARY SPACING
        # =========================================================

        current_length += 2

    # =============================================================
    # FINAL CHUNK
    # =============================================================

    if current_sentences:

        chunk = " ".join(current_sentences).strip()

        if len(chunk) >= min_chunk_size:
            chunks.append(chunk)

    # =============================================================
    # DEDUPLICATION
    # =============================================================

    unique_chunks = []
    seen = set()

    for chunk in chunks:

        key = chunk[:120]

        if key not in seen:
            seen.add(key)
            unique_chunks.append(chunk)

    return unique_chunks