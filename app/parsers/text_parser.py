from app.core.config import MAX_TEXT
from app.core.exceptions import InputTooLarge


def parse_text(text: str) -> str:
    if len(text) > MAX_TEXT:
        raise InputTooLarge("본문 길이 제한을 초과했습니다.")
    return text.replace("\r\n", "\n").replace("\r", "\n").strip()
