from pathlib import Path

from pptx import Presentation

from utils.schemas import DocumentSection, ParsedDocument


def parse_pptx(file_path: Path) -> ParsedDocument:
    if file_path.suffix.lower() == ".ppt":
        raise ValueError("Legacy .ppt files must be converted to .pptx before parsing.")

    presentation = Presentation(file_path)
    sections: list[DocumentSection] = []
    titles: list[str] = []
    table_count = 0

    for slide_index, slide in enumerate(presentation.slides, start=1):
        text_parts: list[str] = []
        tables: list[list[list[str]]] = []
        title = f"Slide {slide_index}"

        if slide.shapes.title and slide.shapes.title.text.strip():
            title = slide.shapes.title.text.strip()
            titles.append(title)

        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                text_parts.append(shape.text.strip())
            if shape.has_table:
                rows = [[cell.text.strip() for cell in row.cells] for row in shape.table.rows]
                if rows:
                    tables.append(rows)
                    table_count += 1

        sections.append(
            DocumentSection(
                title=title,
                heading=title,
                text="\n".join(dict.fromkeys(text_parts)),
                tables=tables,
                metadata={"slide": slide_index},
            )
        )

    metadata = {
        "source_type": "pptx",
        "title": file_path.stem,
        "slide_count": len(presentation.slides),
        "headings": titles,
        "table_count": table_count,
    }
    return ParsedDocument(metadata=metadata, sections=sections)
