import json
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from parsers.document_parser import SUPPORTED_EXTENSIONS
from utils.config import settings


def ensure_storage() -> None:
    settings.uploads_dir.mkdir(parents=True, exist_ok=True)
    settings.outputs_dir.mkdir(parents=True, exist_ok=True)


async def save_upload(file: UploadFile) -> tuple[str, Path]:
    ensure_storage()
    extension = Path(file.filename or "").suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {extension}")

    document_id = uuid4().hex
    document_dir = settings.uploads_dir / document_id
    document_dir.mkdir(parents=True, exist_ok=True)
    destination = document_dir / Path(file.filename).name

    with destination.open("wb") as buffer:
        while chunk := await file.read(1024 * 1024):
            buffer.write(chunk)
    return document_id, destination


def save_json(document_id: str, filename: str, payload: dict) -> Path:
    output_dir = settings.document_output_dir(document_id)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / filename
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=True), encoding="utf-8")
    return path


def load_json(document_id: str, filename: str) -> dict:
    path = settings.document_output_dir(document_id) / filename
    return json.loads(path.read_text(encoding="utf-8"))
