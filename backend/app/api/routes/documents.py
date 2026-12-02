
import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.storage import supabase, STORAGE_BUCKET
from app.models.document import Document

router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/upload")
def upload_document(
    file: UploadFile = File(...),
    document_type: str = Form(...),
    db: Session = Depends(get_db)
):
    # 1. Validate the document type
    document_type = document_type.strip().lower()
    if document_type not in ["policy", "claim"]:
        raise HTTPException(
            status_code=400,
            detail="Document type must be policy or claim"
        )

    # 2. Validate the filename
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    # 3. Read and validate the PDF
    file_bytes = file.file.read()

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="PDF must be smaller than 10 MB"
        )

    if not file_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    # 4. Generate a unique storage path
    storage_path = f"{document_type}/{uuid.uuid4()}.pdf"

    # 5. Upload the PDF to Supabase Storage
    try:
        supabase.storage.from_(STORAGE_BUCKET).upload(
            path=storage_path,
            file=file_bytes,
            file_options={
                "content-type": "application/pdf"
            }
        )

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Failed to upload PDF to Supabase Storage"
        ) from exc

    # 6. Create a database record
    document = Document(
        file_name=file.filename,
        storage_path=storage_path,
        document_type=document_type,
        mime_type="application/pdf",
        processing_status="uploaded"
    )

    try:
        db.add(document)
        db.commit()
        db.refresh(document)

    except SQLAlchemyError as exc:
        db.rollback()

        # Remove the uploaded file if database saving fails
        try:
            supabase.storage.from_(STORAGE_BUCKET).remove(
                [storage_path]
            )
        except Exception:
            pass

        raise HTTPException(
            status_code=500,
            detail="Failed to save document information"
        ) from exc

    # 7. Return the upload result
    return {
        "message": "Document uploaded successfully",
        "document_id": str(document.id),
        "file_name": document.file_name,
        "storage_path": document.storage_path,
        "document_type": document.document_type,
        "status": document.processing_status
    }
