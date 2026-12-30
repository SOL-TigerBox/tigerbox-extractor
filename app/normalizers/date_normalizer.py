import re
from datetime import date, time, timedelta

DEFAULT_YEAR = 2026


def normalize_date(
    value: str, received: date | None = None, replied: date | None = None
) -> str | None:
    text = re.sub(r"\s+", "", value)
    if text == "당일":
        return replied.isoformat() if replied else None
    if text == "내일":
        return (received + timedelta(days=1)).isoformat() if received else None
    start = re.split(r"[~～]", text, maxsplit=1)[0]
    match = re.fullmatch(r"(?:(\d{4})[년./-])?(\d{1,2})[월./-](\d{1,2})[일.]?", start)
    if not match:
        return None
    year, month, day = match.groups()
    if year:
        y = int(year)
    elif received:
        y = received.year + int(received.month == 12 and int(month) == 1)
    else:
        y = DEFAULT_YEAR
    try:
        return date(y, int(month), int(day)).isoformat()
    except ValueError:
        return None


def normalize_time(value: str) -> str | None:
    text = re.sub(r"\s+", "", value)
    m = re.fullmatch(r"(오전|오후)?(\d{1,2})(?::(\d{2})|시(?:(\d{1,2})분?)?)", text)
    if not m:
        return None
    period, h, minutes, kr_minutes = m.groups()
    hour = int(h)
    if period:
        if not 1 <= hour <= 12:
            return None
        hour = hour % 12 + (12 if period == "오후" else 0)
    try:
        return time(hour, int(minutes or kr_minutes or 0)).strftime("%H:%M")
    except ValueError:
        return None
