from fastapi import APIRouter
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import Document

router = APIRouter()

# =========================================================
# GET DOCUMENTS
# =========================================================

@router.get("/documents")
def get_documents():

    db: Session = SessionLocal()

    try:

        documents = db.query(Document).all()

        return [
            {
                "id": doc.id,
                "filename": doc.filename,
                "content_type": doc.content_type
            }
            for doc in documents
        ]

    finally:
        db.close()