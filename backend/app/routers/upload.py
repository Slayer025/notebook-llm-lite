from fastapi import APIRouter, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
import shutil
import os
import uuid

from app.database import SessionLocal
from app.models import Document, DocumentChunk
from app.services.parser import extract_text
from app.services.chunking import chunk_text
from app.services.embeddings import generate_embedding

router = APIRouter()

# =====================================================
# CONFIG
# =====================================================

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf"}

MAX_FILE_SIZE_MB = 50
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024


# =====================================================
# ROUTE
# =====================================================

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    db: Session = SessionLocal()

    filepath = None

    try:
        # =====================================================
        # VALIDATE FILE
        # =====================================================

        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="Invalid filename"
            )

        extension = os.path.splitext(file.filename)[1].lower()

        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are supported"
            )

        # =====================================================
        # READ FILE CONTENT
        # =====================================================

        contents = await file.read()

        if len(contents) > MAX_FILE_SIZE_BYTES:
            raise HTTPException(
                status_code=400,
                detail=f"File exceeds {MAX_FILE_SIZE_MB}MB limit"
            )

        # =====================================================
        # GENERATE SAFE UNIQUE FILENAME
        # =====================================================

        unique_prefix = str(uuid.uuid4())[:8]

        stored_filename = f"{unique_prefix}_{file.filename}"

        filepath = os.path.join(UPLOAD_DIR, stored_filename)

        # =====================================================
        # SAVE FILE
        # =====================================================

        with open(filepath, "wb") as buffer:
            buffer.write(contents)

        # =====================================================
        # EXTRACT TEXT
        # =====================================================

        print(f"[INFO] Extracting text from: {file.filename}")

        text = extract_text(filepath)

        if not text or not text.strip():
            raise HTTPException(
                status_code=400,
                detail="Could not extract text from document"
            )

        print(f"[INFO] Extracted {len(text)} characters")

        # =====================================================
        # CREATE DOCUMENT RECORD
        # =====================================================

        document = Document(
            filename=file.filename,
            content_type=file.content_type
        )

        db.add(document)
        db.flush()

        # =====================================================
        # CHUNK TEXT
        # =====================================================

        chunks = chunk_text(text)

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="No chunks generated"
            )

        print(f"[INFO] Generated {len(chunks)} chunks")

        stored_chunks = 0
        failed_chunks = 0

        # =====================================================
        # STORE CHUNKS
        # =====================================================

        for idx, chunk in enumerate(chunks):

            try:
                # Skip tiny/noisy chunks
                if len(chunk.strip()) < 30:
                    continue

                embedding = generate_embedding(chunk)

                # =====================================================
                # VALIDATE EMBEDDING
                # =====================================================

                if not isinstance(embedding, list):
                    failed_chunks += 1
                    continue

                if len(embedding) != 384:
                    failed_chunks += 1
                    continue

                db.add(
                    DocumentChunk(
                        document_id=document.id,
                        filename=file.filename,
                        chunk_index=idx,
                        page_number=None,
                        content=chunk,
                        embedding=embedding
                    )
                )

                stored_chunks += 1

            except Exception as chunk_error:
                print(f"[CHUNK ERROR] Chunk {idx}: {chunk_error}")
                failed_chunks += 1
                continue

        # =====================================================
        # ENSURE SOMETHING WAS STORED
        # =====================================================

        if stored_chunks == 0:
            raise HTTPException(
                status_code=500,
                detail="No valid chunks were stored"
            )

        # =====================================================
        # FINAL COMMIT
        # =====================================================

        db.commit()

        return {
            "status": "success",
            "document_id": document.id,
            "filename": file.filename,
            "chunks_stored": stored_chunks,
            "failed_chunks": failed_chunks
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()

        print(f"[UPLOAD ERROR]: {e}")

        raise HTTPException(
            status_code=500,
            detail=f"Upload failed: {str(e)}"
        )

    finally:
        db.close()