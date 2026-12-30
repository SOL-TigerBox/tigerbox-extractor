from io import BytesIO

import pytest
from openpyxl import Workbook
from PIL import Image
from pypdf import PdfWriter

from app.core.config import MAX_ATTACHMENTS, MAX_BYTES, MAX_TEXT
from app.core.exceptions import InputError, InputTooLarge, UnsupportedFormat
from app.schemas.extraction import Attachment
from app.services.extraction_service import prepare_input
from app.services.file_service import parse_file


def test_text_only():
    result = prepare_input("SMS", "  A\r\nB ")
    assert (result.channel, result.text, result.files) == ("SMS", "A\nB", ())


def test_email_with_multiple_attachments():
    png, pdf, xlsx = BytesIO(), BytesIO(), BytesIO()
    Image.new("RGB", (8, 8)).save(png, format="PNG")
    writer = PdfWriter()
    writer.add_blank_page(width=100, height=100)
    writer.write(pdf)
    workbook = Workbook()
    workbook.active.append(["container", 2])
    for state in ("hidden", "veryHidden"):
        sheet = workbook.create_sheet(state)
        sheet.sheet_state = state
        sheet.append(["skip-this-cell"])
    workbook.create_sheet("next").append(["sample"])
    workbook.save(xlsx)
    workbook.close()
    files = [
        Attachment("캡처.PNG", png.getvalue()),
        Attachment("scan.pdf", pdf.getvalue()),
        Attachment("표.xlsx", xlsx.getvalue()),
    ]
    result = prepare_input("EMAIL", "sample body", files)
    assert result.text == "sample body"
    assert [f.source for f in result.files] == files
    assert [f.file_type for f in result.files] == ["png", "pdf", "xlsx"]
    assert result.files[0].text == result.files[1].text == ""
    assert "container\t2" in result.files[2].text
    assert "next" in result.files[2].text
    assert "hidden" not in result.files[2].text.lower()
    assert "skip-this-cell" not in result.files[2].text
    assert prepare_input("KAKAO", files=files[:1]).files[0] == result.files[0]


@pytest.mark.parametrize(
    ("name", "data", "error"),
    [
        ("unreadable.pdf", b"%PDF-1.4\n", InputError),
        ("broken.png", b"\x89PNG\r\n\x1a\n", InputError),
        ("broken.xlsx", b"PK\x03\x04", InputError),
        ("unknown.exe", b"test", UnsupportedFormat),
        ("fake.pdf", b"wrong", UnsupportedFormat),
        ("../file.pdf", b"wrong", InputError),
        ("empty.png", b"", InputError),
    ],
)
def test_invalid_files(name, data, error):
    with pytest.raises(error):
        parse_file(Attachment(name, data))


def test_limits():
    with pytest.raises(InputTooLarge):
        prepare_input(
            "MAIL", files=[Attachment("a.pdf", b"abc")] * (MAX_ATTACHMENTS + 1)
        )
    with pytest.raises(InputTooLarge):
        prepare_input(
            "MAIL", files=[Attachment("a.pdf", b"x" * (MAX_BYTES // 2 + 1))] * 2
        )
    with pytest.raises(InputTooLarge):
        prepare_input("MAIL", text="x" * (MAX_TEXT + 1))


@pytest.mark.parametrize(("channel", "body"), [(" ", "hello"), ("MAIL", "  ")])
def test_empty_input(channel, body):
    with pytest.raises(InputError):
        prepare_input(channel, body)
