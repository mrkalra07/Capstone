from concurrent.futures import ThreadPoolExecutor

from summarizer.chunker import chunk_sections
from summarizer.groq_client import GroqSummarizer
from summarizer.keywords import extract_keywords
from summarizer.prompts import chunk_prompt, reduce_prompt
from utils.config import settings
from utils.schemas import SummarizeResponse
from vector_db.embeddings import embed_texts
from vector_db.pinecone_client import upsert_chunks


def summarize_document(
    document_id: str,
    sections: list[dict],
    summary_type: str,
    language: str,
) -> SummarizeResponse:
    chunks = chunk_sections(sections)
    if not chunks:
        raise ValueError("No text chunks were produced from this document.")

    if settings.vector_storage_enabled:
        embeddings = embed_texts([chunk["text"] for chunk in chunks])
        upsert_chunks(document_id=document_id, chunks=chunks, embeddings=embeddings)

    llm = GroqSummarizer()
    prompts = [chunk_prompt(chunk["text"], language) for chunk in chunks]
    with ThreadPoolExecutor(max_workers=max(1, settings.summary_workers)) as executor:
        partial_summaries = list(executor.map(llm.complete, prompts))

    final_summary = llm.complete(reduce_prompt(partial_summaries, summary_type, language))
    keywords = extract_keywords(" ".join(chunk["text"] for chunk in chunks))

    return SummarizeResponse(
        document_id=document_id,
        summary_type=summary_type,
        language=language,
        summary=final_summary,
        key_points=_extract_key_points(final_summary),
        keywords=keywords,
        chunk_count=len(chunks),
        progress=80,
    )


def _extract_key_points(summary: str) -> list[str]:
    points = []
    for line in summary.splitlines():
        stripped = line.strip(" -•\t")
        if stripped and (line.lstrip().startswith(("-", "*", "•")) or stripped[:2].isdigit()):
            points.append(stripped)
    return points[:12]
