# API Documentation

Base URL: `http://localhost:8000`

## GET /health

Returns service status.

```json
{
  "status": "ok",
  "service": "document-summarizer-voice-api",
  "timestamp": "2026-05-21T00:00:00+00:00"
}
```

## POST /upload

Uploads a document, parses it, and cleans extracted sections with PySpark.

Form data:

- `file`: PDF, DOCX, TXT, PPTX. Legacy PPT is detected but should be converted to PPTX before parsing.

Response:

```json
{
  "document_id": "abc123",
  "filename": "report.pdf",
  "message": "Document uploaded, parsed, and cleaned successfully.",
  "metadata": {
    "source_type": "pdf",
    "page_count": 12,
    "table_count": 2
  },
  "section_count": 12,
  "progress": 35
}
```

## POST /summarize

Chunks the cleaned document with LangChain, creates MiniLM embeddings, optionally stores chunks in Pinecone, and runs Groq map-reduce summarization.

Request:

```json
{
  "document_id": "abc123",
  "summary_type": "medium",
  "language": "English"
}
```

Allowed `summary_type` values: `short`, `medium`, `detailed`.

Response:

```json
{
  "document_id": "abc123",
  "summary_type": "medium",
  "language": "English",
  "summary": "...",
  "key_points": ["..."],
  "keywords": ["market", "revenue"],
  "chunk_count": 18,
  "progress": 80
}
```

## POST /generate-audio

Creates an MP3 narration with gTTS.

Request:

```json
{
  "document_id": "abc123",
  "text": "Optional custom narration text",
  "language": "en",
  "slow": false
}
```

Response:

```json
{
  "document_id": "abc123",
  "language": "en",
  "audio_url": "/outputs/abc123/summary-20260521000000.mp3",
  "audio_path": "D:\\Capstone\\outputs\\abc123\\summary-20260521000000.mp3",
  "progress": 100
}
```
