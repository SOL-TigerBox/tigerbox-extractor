from datetime import date

import pytest

from app.normalizers.codebook import Codebook
from app.normalizers.date_normalizer import normalize_date
from app.services.normalization_service import normalize_order

# Synthetic mappings only. Never include the supplied lookup tables in tests.
TABLE = """
## 컨테이너 규격
| 코드 | 다른 표기 |
| DEMO | Test-spec, SAMPLE |
## 터미널
| 코드 | 이름 | 다른 표기 |
| PORT | 예시 부두 | 00112233, 가상항 |
## 선사
| 코드 | 이름 | 다른 표기 |
| LINE | 가상 해운 | testline |
"""
BOOK = Codebook.from_markdown(TABLE)


@pytest.mark.parametrize(
    ("name", "raw", "expected"),
    [
        ("workDate", "2028년 2월 29일", "2028-02-29"),
        ("workDate", "2028.03.07 ~ 2028.03.10", "2028-03-07"),
        ("workDate", "8월 9일", "2026-08-09"),
        ("workTime", "오후 3시 05분", "15:05"),
        ("workTime", "오전 12시", "00:00"),
        ("workTime", "오후 12시", "12:00"),
        ("workTime", "7:02", "07:02"),
        ("containerNo", "test-123 4567", "TEST1234567"),
        ("containerSpec", "test-SPEC", "DEMO"),
        ("containerSpec", "가상특장차", "가상특장차"),
        ("workPlace", "예시부두", "PORT"),
        ("loadingPlace", "00112233-99", "PORT"),
        ("unloadingPlace", "가상 창고", "가상 창고"),
        ("shippingLine", "TestLine", "LINE"),
        ("shippingLine", "미등록 선사", "미등록 선사"),
        ("voyageNo", "V-099Z", "099Z"),
        ("weightKg", "1.25톤", 1250),
        ("weightKg", "3,210.5 kg", 3210.5),
        ("weightKg", 0, 0),
        ("temperature", "−7 ℃", "-7"),
        ("temperature", "5°C ~ 8°C", "5~8"),
        ("unNo", "UN 0012", "0012"),
        ("blNo", ["A1", " B2 "], "A1,B2"),
        ("cargo", "   ", None),
    ],
)
def test_normalization(name, raw, expected):
    order = {name: raw}
    result = normalize_order(order, BOOK)
    assert result.values[name] == expected
    assert not result.review_fields
    assert order[name] == raw
    assert normalize_order(result.values, BOOK).values == result.values


@pytest.mark.parametrize(
    ("name", "raw", "expected"),
    [
        ("containerSpec", "45x3", "45FT"),
        ("containerSpec", "40FT", "40FT"),
        ("containerSpec", "DRY", None),
        ("containerSpec", "NDG", None),
        ("workDate", "31일", None),
        ("workDate", "내일", None),
        ("workDate", "2027-02-29", None),
        ("workTime", "오전", None),
        ("workTime", "24:00", None),
        ("containerNo", "bad", None),
        ("weightKg", "1,2kg", None),
        ("temperature", "32°F", None),
        ("loadingPlace", "부산신항", "부산신항"),
        ("unloadingPlace", "ETRANS 참조", None),
        ("unNo", "123", None),
    ],
)
def test_review_preserves_original(name, raw, expected):
    row = normalize_order({name: raw}, BOOK)
    assert row.values[name] == expected
    assert row.originals[name] == raw
    assert row.review_fields == (name,)


def test_dates_with_context():
    received = date(2026, 12, 31)
    assert normalize_date("내일", received) == "2027-01-01"
    assert normalize_date("1/9", received) == "2027-01-09"
    assert normalize_date("당일", received) is None
    assert normalize_date("당일", received, date(2027, 1, 2)) == "2027-01-02"


def test_no_inference_or_status_decision():
    row = normalize_order(
        {
            "weightKg": 500,
            "blNo": "TESTLINE99",
            "shippingLine": None,
            "isDangerous": False,
        },
        BOOK,
        is_total_weight=True,
    )
    assert row.values == {
        "weightKg": None,
        "blNo": "TESTLINE99",
        "shippingLine": None,
        "isDangerous": False,
    }
    assert row.review_fields == ("weightKg",)


def test_invalid_codebook():
    with pytest.raises(ValueError):
        Codebook.from_markdown("")
    with pytest.raises(ValueError):
        Codebook.from_markdown(TABLE + "| OTHER | testline | |")
