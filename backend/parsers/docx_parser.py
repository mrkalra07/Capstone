from pathlib import Path

from docx import Document

from utils.schemas import DocumentSection, ParsedDocument


def parse_docx(file_path: Path) -> ParsedDocument:
    document = Document(file_path)
    sections: list[DocumentSection] = []
    current_heading = file_path.stem
    current_text: list[str] = []
    headings: list[str] = []

    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if not text:
            continue
        style_name = paragraph.style.name.lower() if paragraph.style else ""
        if "heading" in style_name or "title" in style_name:
            if current_text:
                sections.append(DocumentSection(title=current_heading, heading=current_heading, text="\n".join(current_text)))
                current_text = []
            current_heading = text
            headings.append(text)
        else:
            current_text.append(text)

    if current_text:
        sections.append(DocumentSection(title=current_heading, heading=current_heading, text="\n".join(current_text)))

    tables = []
    for table in document.tables:
        rows = [[cell.text.strip() for cell in row.cells] for row in table.rows]
        if rows:
            tables.append(rows)

    if tables:
        sections.append(DocumentSection(title="Tables", heading="Tables", text=_tables_to_text(tables), tables=tables))

    metadata = {
        "source_type": "docx",
        "title": file_path.stem,
        "headings": headings,
        "paragraph_count": len(document.paragraphs),
        "table_count": len(tables),
    }
    return ParsedDocument(metadata=metadata, sections=sections)


def _tables_to_text(tables: list[list[list[str]]]) -> str:
    lines: list[str] = []
    for table_index, table in enumerate(tables, start=1):
        lines.append(f"Table {table_index}")
        lines.extend(" | ".join(row) for row in table)
    return "\n".join(lines)
