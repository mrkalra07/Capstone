from datetime import datetime, timezone

from gtts import gTTS

from utils.config import settings
from utils.schemas import AudioResponse


def generate_audio(document_id: str, text: str, language: str = "en", slow: bool = False) -> AudioResponse:
    output_dir = settings.document_output_dir(document_id)
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = f"summary-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}.mp3"
    path = output_dir / filename

    narration = _podcast_style_text(text)
    tts = gTTS(text=narration, lang=language, slow=slow)
    tts.save(str(path))

    return AudioResponse(
        document_id=document_id,
        language=language,
        audio_url=f"/outputs/{document_id}/{filename}",
        audio_path=str(path),
        progress=100,
    )


def _podcast_style_text(text: str) -> str:
    intro = "Welcome. Here is a clear narration of the document summary. "
    outro = " That concludes the summary."
    return f"{intro}{text}{outro}"
