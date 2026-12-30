import re

from app.normalizers.codebook import key


def normalize_location(value: str, codes: dict[str, str]) -> tuple[str | None, bool]:
    token = key(value)
    if token == "ETRANS참조":
        return None, True
    if token in {"신항", "부산신항", "북항", "부산북항", "구항"}:
        return ("부산북항" if token == "구항" else value), True
    token = re.sub(r"^([0-9]{8})-\d+$", r"\1", token)
    return codes.get(token, value), False
