import re

from app.normalizers.codebook import key


def normalize_carrier(value: str, codes: dict[str, str]) -> str:
    return codes.get(key(value), value)


def normalize_voyage(value: str) -> str | None:
    return re.sub(r"^V-\s*", "", value, flags=re.I) or None
