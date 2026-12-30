from collections.abc import Sequence

from app.core.config import MAX_ATTACHMENTS, MAX_BYTES
from app.core.exceptions import InputError, InputTooLarge
from app.parsers.text_parser import parse_text
from app.schemas.extraction import Attachment, PreparedInput
from app.services.file_service import parse_file


def prepare_input(
    channel: str, text: str = "", files: Sequence[Attachment] = ()
) -> PreparedInput:
    body = parse_text(text)
    if not channel.strip():
        raise InputError("입력 채널이 필요합니다.")
    if not body and not files:
        raise InputError("본문 또는 첨부파일이 필요합니다.")
    if len(files) > MAX_ATTACHMENTS or sum(len(f.content) for f in files) > MAX_BYTES:
        raise InputTooLarge("첨부파일 개수 또는 전체 용량 제한을 초과했습니다.")
    return PreparedInput(channel.strip(), body, tuple(parse_file(f) for f in files))
