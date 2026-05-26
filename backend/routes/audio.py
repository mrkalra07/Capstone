from fastapi import APIRouter, HTTPException

from tts.generator import generate_audio
from utils.schemas import AudioRequest, AudioResponse
from utils.storage import load_json, save_json

router = APIRouter(tags=["audio"])


@router.post("/generate-audio", response_model=AudioResponse)
async def generate_summary_audio(request: AudioRequest) -> AudioResponse:
    try:
        summary_payload = load_json(request.document_id, "summary.json")
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Summary not found. Generate a summary first.") from exc

    text = request.text or summary_payload.get("summary", "")
    if not text.strip():
        raise HTTPException(status_code=400, detail="No text available for audio generation.")

    try:
        response = generate_audio(
            document_id=request.document_id,
            text=text,
            language=request.language,
            slow=request.slow,
        )
        save_json(request.document_id, "audio.json", response.model_dump())
        return response
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Audio generation failed: {exc}") from exc
