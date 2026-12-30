import math
import re
from decimal import Decimal


def normalize_weight(value: str) -> int | float | None:
    """Only accept a single per-container gross weight, never split a total."""
    m = re.fullmatch(
        r"(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?\s*(kg|㎏|킬로그램|t|ton|tons|mt|톤)?",
        value,
        re.I,
    )
    if not m:
        return None
    kg = Decimal(m[1].replace(",", "") + (m[2] or ""))
    if (m[3] or "").lower() in {"t", "ton", "tons", "mt", "톤"}:
        kg *= 1000
    if not math.isfinite(float(kg)):
        return None
    return int(kg) if kg == kg.to_integral_value() else float(kg)


def normalize_temperature(value: str) -> str | None:
    text = re.sub(r"\s+", "", value).replace("−", "-")
    number = r"([+-]?\d+(?:\.\d+)?)"
    unit = r"(?:℃|°C|도|C)?"
    m = re.fullmatch(number + unit + "(?:[~～]" + number + unit + ")?", text, re.I)
    if not m:
        return None
    return "~".join(v.lstrip("+") for v in m.groups() if v is not None)
