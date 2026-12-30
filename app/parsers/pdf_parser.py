from io import BytesIO

from pypdf import PdfReader

from app.core.config import MAX_PAGES, MAX_TEXT
from app.core.exceptions import InputError, InputTooLarge


def parse_pdf(data: bytes) -> str:
    reader = PdfReader(BytesIO(data))
    if reader.is_encrypted or not reader.pages:
        raise InputError("암호로 보호되었거나 페이지가 없는 PDF입니다.")
    if len(reader.pages) > MAX_PAGES:
        raise InputTooLarge("PDF 페이지 제한을 초과했습니다.")
    pages = []
    total = 0
    for page in reader.pages:
        text = page.extract_text() or ""
        total += len(text)
        if total > MAX_TEXT:
            raise InputTooLarge("PDF 텍스트 제한을 초과했습니다.")
        pages.append(text)
    return "\n".join(pages).strip()
