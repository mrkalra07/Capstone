from fastapi import APIRouter, File, HTTPException, UploadFile

from parsers.document_parser import parse_document
from spark_pipeline.cleaner import clean_document_sections
from utils.schemas import UploadResponse
from utils.storage import save_json, save_upload

router = APIRouter(tags=["documents"])


@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)) -> UploadResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="A filename is required.")

    try:
        document_id, file_path = await save_upload(file)
        parsed = parse_document(file_path)
        cleaned_sections = clean_document_sections(parsed.sections)

        payload = {
            "document_id": document_id,
            "filename": file.filename,
            "file_path": str(file_path),
            "metadata": parsed.metadata,
            "sections": [section.model_dump() for section in cleaned_sections],
            "status": "parsed_and_cleaned",
            "progress": 35,
        }
        save_json(document_id, "document.json", payload)

        return UploadResponse(
            document_id=document_id,
            filename=file.filename,
            message="Document uploaded, parsed, and cleaned successfully.",
            metadata=parsed.metadata,
            section_count=len(cleaned_sections),
            progress=35,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Upload failed: {exc}") from exc
