from fastapi import APIRouter, HTTPException

from summarizer.pipeline import summarize_document
from utils.schemas import SummarizeRequest, SummarizeResponse
from utils.storage import load_json, save_json

router = APIRouter(tags=["summaries"])


@router.post("/summarize", response_model=SummarizeResponse)
async def summarize(request: SummarizeRequest) -> SummarizeResponse:
    try:
        document = load_json(request.document_id, "document.json")
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Document not found. Upload it first.") from exc

    try:
        result = summarize_document(
            document_id=request.document_id,
            sections=document["sections"],
            summary_type=request.summary_type,
            language=request.language,
        )
        save_json(request.document_id, "summary.json", result.model_dump())
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Summarization failed: {exc}") from exc
