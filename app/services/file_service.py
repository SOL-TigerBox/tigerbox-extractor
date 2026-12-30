from pathlib import PureWindowsPath
from struct import error as StructError
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

from defusedxml.common import DefusedXmlException
from openpyxl.utils.exceptions import InvalidFileException
from PIL.Image import DecompressionBombError
from pypdf.errors import PyPdfError

from app.core.config import MAX_BYTES
from app.core.exceptions import InputError, InputTooLarge, UnsupportedFormat
from app.parsers.excel_parser import parse_excel
from app.parsers.image_parser import parse_image
from app.parsers.pdf_parser import parse_pdf
from app.schemas.enums import FileType
from app.schemas.extraction import Attachment, ParsedFile

PARSERS = {
    FileType.PNG: (b"\x89PNG\r\n\x1a\n", parse_image),
    FileType.PDF: (b"%PDF-", parse_pdf),
    FileType.XLSX: (b"PK\x03\x04", parse_excel),
}


def parse_file(source: Attachment) -> ParsedFile:
    path = PureWindowsPath(source.filename)
    if not path.name or path.name != source.filename or "\x00" in source.filename:
        raise InputError("경로 없이 파일명만 전달해 주세요.")
    if not source.content:
        raise InputError("빈 파일입니다.")
    if len(source.content) > MAX_BYTES:
        raise InputTooLarge("파일 크기 제한을 초과했습니다.")
    try:
        kind = FileType(path.suffix.lower()[1:])
    except ValueError as exc:
        raise UnsupportedFormat("PDF, PNG, XLSX만 지원합니다.") from exc
    signature, parser = PARSERS[kind]
    if not source.content.startswith(signature):
        raise UnsupportedFormat("확장자와 파일 내용이 일치하지 않습니다.")
    try:
        text = parser(source.content)
    except InputError:
        raise
    except (
        OSError,
        ValueError,
        SyntaxError,
        KeyError,
        EOFError,
        BadZipFile,
        InvalidFileException,
        PyPdfError,
        DefusedXmlException,
        ParseError,
        DecompressionBombError,
        StructError,
        IndexError,
        TypeError,
    ) as exc:
        raise InputError("손상되었거나 읽을 수 없는 파일입니다.") from exc
    return ParsedFile(source, kind, text)
