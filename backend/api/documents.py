import sqlite3
from typing import Annotated

from fastapi import (
    APIRouter,
    File,
    HTTPException,
    UploadFile,
)

from backend.config import get_settings
from backend.ingestion.pipeline import (
    DuplicateDocumentError,
    delete_document,
    get_document,
    ingest_document,
    list_documents,
)
from backend.schemas import DocumentResponse

router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"],
)


@router.post(
    "/upload",
    response_model=DocumentResponse,
    status_code=201,
)
def upload_document(
    file: Annotated[UploadFile, File()],
):
    limit = get_settings().max_upload_mb * 1024 * 1024

    try:
        content = file.file.read(limit + 1)

        if len(content) > limit:
            raise HTTPException(
                status_code=413,
                detail="File size limit exceeded",
            )

        return ingest_document(
            file.filename or "",
            content,
        )

    except DuplicateDocumentError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc

    except sqlite3.IntegrityError as exc:
        raise HTTPException(
            status_code=409,
            detail="Document storage conflict",
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    finally:
        file.file.close()


@router.get(
    "",
    response_model=list[DocumentResponse],
)
def documents():
    return list_documents()


@router.get(
    "/{document_id}",
    response_model=DocumentResponse,
)
def document_details(document_id: str):
    try:
        return get_document(document_id)

    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc


@router.delete("/{document_id}")
def remove_document(document_id: str):
    try:
        delete_document(document_id)

        return {
            "status": "deleted",
            "document_id": document_id,
        }

    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc
