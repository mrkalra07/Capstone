from pathlib import Path

from parsers.docx_parser import parse_docx
from parsers.pdf_parser import parse_pdf
from parsers.pptx_parser import parse_pptx
from parsers.txt_parser import parse_txt
from utils.schemas import ParsedDocument

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".ppt", ".pptx", ".txt"}


def parse_document(file_path: Path) -> ParsedDocument:
    extension = file_path.suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {extension}. Supported: {', '.join(sorted(SUPPORTED_EXTENSIONS))}")

    if extension == ".pdf":
        return parse_pdf(file_path)
    if extension == ".docx":
        return parse_docx(file_path)
    if extension in {".ppt", ".pptx"}:
        return parse_pptx(file_path)
    return parse_txt(file_path)
