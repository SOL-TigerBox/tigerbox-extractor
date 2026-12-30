from io import BytesIO

from PIL import Image

from app.core.config import MAX_PIXELS
from app.core.exceptions import InputError, InputTooLarge


def parse_image(data: bytes) -> str:
    with Image.open(BytesIO(data), formats=["PNG"]) as image:
        if image.width * image.height > MAX_PIXELS:
            raise InputTooLarge("이미지 해상도 제한을 초과했습니다.")
        if image.is_animated:
            raise InputError("단일 PNG 이미지만 처리할 수 있습니다.")
        image.verify()
    with Image.open(BytesIO(data), formats=["PNG"]) as image:
        image.load()
    # Keep the original bytes for vision/OCR, without inventing text.
    return ""
