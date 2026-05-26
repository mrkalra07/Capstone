from typing import Literal

from pydantic import BaseModel, Field

SummaryType = Literal["short", "medium", "detailed"]


class DocumentSection(BaseModel):
    title: str
    heading: str | None = None
    text: str
    tables: list[list[list[str]]] = Field(default_factory=list)
    metadata: dict = Field(default_factory=dict)


class ParsedDocument(BaseModel):
    metadata: dict = Field(default_factory=dict)
    sections: list[DocumentSection]


class UploadResponse(BaseModel):
    document_id: str
    filename: str
    message: str
    metadata: dict
    section_count: int
    progress: int


class SummarizeRequest(BaseModel):
    document_id: str
    summary_type: SummaryType = "medium"
    language: str = "English"


class SummarizeResponse(BaseModel):
    document_id: str
    summary_type: SummaryType
    language: str
    summary: str
    key_points: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    chunk_count: int
    progress: int


class AudioRequest(BaseModel):
    document_id: str
    text: str | None = None
    language: str = "en"
    slow: bool = False


class AudioResponse(BaseModel):
    document_id: str
    language: str
    audio_url: str
    audio_path: str
    progress: int
