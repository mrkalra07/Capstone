from pathlib import Path

import fitz

from utils.schemas import DocumentSection, ParsedDocument


def parse_pdf(file_path: Path) -> ParsedDocument:
    doc = fitz.open(file_path)
    sections: list[DocumentSection] = []
    titles: list[str] = []
    tables: list[list[list[str]]] = []

    for page_index, page in enumerate(doc, start=1):
        blocks = page.get_text("dict").get("blocks", [])
        page_text_parts: list[str] = []

        for block in blocks:
            if block.get("type") != 0:
                continue
            block_text = " ".join(
                span.get("text", "").strip()
                for line in block.get("lines", [])
                for span in line.get("spans", [])
                if span.get("text", "").strip()
            )
            if not block_text:
                continue
            page_text_parts.append(block_text)
            if _looks_like_heading(block):
                titles.append(block_text)

        table_text = _extract_tables(page)
        if table_text:
            tables.extend(table_text)

        sections.append(
            DocumentSection(
                title=f"Page {page_index}",
                heading=titles[-1] if titles else None,
                text="\n".join(page_text_parts),
                tables=table_text,
                metadata={"page": page_index},
            )
        )

    metadata = {
        "source_type": "pdf",
        "page_count": doc.page_count,
        "title": doc.metadata.get("title") or file_path.stem,
        "author": doc.metadata.get("author"),
        "headings": titles[:100],
        "table_count": len(tables),
    }
    doc.close()
    return ParsedDocument(metadata=metadata, sections=sections)


def _looks_like_heading(block: dict) -> bool:
    spans = [span for line in block.get("lines", []) for span in line.get("spans", [])]
    if not spans:
        return False
    text = " ".join(span.get("text", "").strip() for span in spans).strip()
    max_size = max(span.get("size", 0) for span in spans)
    return 0 < len(text) <= 120 and (max_size >= 14 or text.isupper())


def _extract_tables(page) -> list[list[list[str]]]:
    tables: list[list[list[str]]] = []
    try:
        found_tables = page.find_tables()
        for table in found_tables.tables:
            extracted = table.extract()
            if extracted:
                tables.append(extracted)
    except Exception:
        return []
    return tables
