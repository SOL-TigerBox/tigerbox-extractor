import re

from app.normalizers.codebook import key


def normalize_spec(value: str, codes: dict[str, str]) -> tuple[str | None, bool]:
    token = key(value)
    if token in codes:
        return codes[token], False
    size = re.fullmatch(r"(20|40|45)(?:FT|피트|['′])?(?:[X×*]\d+)?", token)
    if size:
        return size[1] + "FT", True
    if token in {"리퍼", "REEFER", "DRY", "DG", "NDG", "NONDG"}:
        return None, True
    return value, False


def normalize_container_number(value: str) -> str | None:
    number = re.sub(r"[\s-]", "", value).upper()
    return number if re.fullmatch(r"[A-Z]{4}[0-9]{7}", number) else None
