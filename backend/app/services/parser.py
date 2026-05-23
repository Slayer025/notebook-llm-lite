import fitz  # PyMuPDF
from docling.document_converter import DocumentConverter

converter = DocumentConverter()


def extract_text(file_path: str) -> str:
    """
    Production-grade PDF extraction pipeline.

    Strategy:
    1. Try fast native PDF text extraction (PyMuPDF)
    2. Fallback to Docling OCR only if needed
    3. Normalize text
    """

    try:
        # =====================================================
        # FAST PATH — NATIVE PDF TEXT EXTRACTION
        # =====================================================
        text = extract_with_pymupdf(file_path)

        # If enough text extracted, use it
        if is_valid_text(text):
            print("[INFO] Using PyMuPDF extraction")
            return clean_text(text)

        # =====================================================
        # FALLBACK — DOCLING OCR
        # =====================================================
        print("[INFO] Falling back to Docling OCR")

        result = converter.convert(file_path)
        document = result.document

        markdown = document.export_to_markdown()

        if not markdown:
            return ""

        return clean_text(markdown)

    except Exception as e:
        print(f"[EXTRACT_TEXT ERROR]: {e}")
        return ""


def extract_with_pymupdf(file_path: str) -> str:
    """
    Fast native PDF text extraction.
    Extremely memory efficient.
    """

    doc = fitz.open(file_path)

    pages = []

    for page in doc:
        text = page.get_text()

        if text:
            pages.append(text)

    return "\n".join(pages)


def is_valid_text(text: str, min_chars: int = 500) -> bool:
    """
    Determines whether extracted text is usable.

    Prevents OCR fallback on valid PDFs.
    """

    if not text:
        return False

    text = text.strip()

    return len(text) >= min_chars


def clean_text(text: str) -> str:
    """
    Normalize extracted text for cleaner chunking and embeddings.
    """

    # Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove tabs
    text = text.replace("\t", " ")

    # Remove excessive spaces
    while "  " in text:
        text = text.replace("  ", " ")

    # Remove excessive blank lines
    while "\n\n\n" in text:
        text = text.replace("\n\n\n", "\n\n")

    # Strip whitespace
    lines = [line.strip() for line in text.splitlines()]

    # Remove empty lines
    lines = [line for line in lines if line]

    return "\n".join(lines)