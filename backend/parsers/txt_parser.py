from pathlib import Path

from utils.schemas import DocumentSection, ParsedDocument


def parse_txt(file_path: Path) -> ParsedDocument:
    text = file_path.read_text(encoding="utf-8", errors="ignore")
    paragraphs = [paragraph.strip() for paragraph in text.split("\n\n") if paragraph.strip()]
    sections = [
        DocumentSection(
            title=f"Section {index}",
            heading=None,
            text=paragraph,
            metadata={"section": index},
        )
        for index, paragraph in enumerate(paragraphs or [text], start=1)
    ]
    return ParsedDocument(
        metadata={
            "source_type": "txt",
            "title": file_path.stem,
            "paragraph_count": len(paragraphs),
            "table_count": 0,
        },
        sections=sections,
    )
