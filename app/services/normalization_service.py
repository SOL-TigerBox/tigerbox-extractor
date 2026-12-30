"""Normalize one already-extracted container row. No model calls or persistence."""

import re
from collections.abc import Mapping
from datetime import date
from typing import Any

from app.normalizers.cargo_normalizer import normalize_temperature, normalize_weight
from app.normalizers.codebook import Codebook
from app.normalizers.container_normalizer import (
    normalize_container_number,
    normalize_spec,
)
from app.normalizers.date_normalizer import normalize_date, normalize_time
from app.normalizers.location_normalizer import normalize_location
from app.normalizers.shipping_normalizer import normalize_carrier, normalize_voyage
from app.schemas.order import NormalizedOrder


def normalize_order(
    order: Mapping[str, Any],
    codebook: Codebook,
    *,
    received: date | None = None,
    replied: date | None = None,
    is_total_weight: bool = False,
) -> NormalizedOrder:
    """Use is_total_weight for a total covering several containers."""
    result = dict(order)
    review = []
    originals = {}
    for name, raw in order.items():
        if raw is None or name in {"status", "missingFields", "isDangerous"}:
            continue
        value = raw.strip() if isinstance(raw, str) else raw
        if value == "":
            result[name] = None
            originals[name] = raw
            continue
        text = str(value)
        uncertain = False
        match name:
            case "workDate":
                value = normalize_date(text, received, replied)
            case "workTime":
                value = normalize_time(text)
            case "containerSpec":
                value, uncertain = normalize_spec(text, codebook.containers)
            case "containerNo":
                value = normalize_container_number(text)
            case "loadingPlace" | "workPlace" | "unloadingPlace":
                value, uncertain = normalize_location(text, codebook.terminals)
            case "shippingLine":
                value = normalize_carrier(text, codebook.carriers)
            case "voyageNo":
                value = normalize_voyage(text)
            case "weightKg":
                value = None if is_total_weight else normalize_weight(text)
            case "temperature":
                value = normalize_temperature(text)
            case "unNo":
                match_un = re.fullmatch(r"(?:UN\s*)?([0-9]{4})", text, re.I)
                value = match_un[1] if match_un else None
            case "blNo" | "bookingNo" | "doNo" | "sealNo":
                parts = value if isinstance(value, list) else text.split(",")
                value = (
                    ",".join(
                        str(p).strip()
                        for p in parts
                        if p is not None and str(p).strip()
                    )
                    or None
                )
        if value is None or uncertain:
            review.append(name)
        if value != raw or uncertain:
            originals[name] = raw
        result[name] = value
    return NormalizedOrder(result, tuple(review), originals)
