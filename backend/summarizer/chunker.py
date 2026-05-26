from langchain_text_splitters import RecursiveCharacterTextSplitter

from utils.schemas import DocumentSection

CHUNK_SIZE = 1800
CHUNK_OVERLAP = 200


def chunk_sections(sections: list[dict] | list[DocumentSection]) -> list[dict]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks: list[dict] = []
    for section_index, section in enumerate(sections):
        section_obj = section if isinstance(section, DocumentSection) else DocumentSection(**section)
        contextual_text = _with_context(section_obj)
        split_texts = splitter.split_text(contextual_text)
        for chunk_index, text in enumerate(split_texts):
            chunks.append(
                {
                    "id": f"s{section_index}-c{chunk_index}",
                    "text": text,
                    "metadata": {
                        "section_title": section_obj.title,
                        "heading": section_obj.heading,
                        **(section_obj.metadata or {}),
                    },
                }
            )
    return chunks


def _with_context(section: DocumentSection) -> str:
    title = section.heading or section.title
    table_text = ""
    if section.tables:
        table_lines = ["Tables:"]
        for table in section.tables:
            table_lines.extend(" | ".join(row) for row in table)
        table_text = "\n" + "\n".join(table_lines)
    return f"Section: {title}\n{section.text}{table_text}".strip()
