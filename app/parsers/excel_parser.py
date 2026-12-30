import csv
from io import BytesIO, StringIO
from zipfile import ZipFile

from openpyxl import load_workbook

from app.core.config import MAX_CELLS, MAX_EXPANDED_BYTES, MAX_TEXT
from app.core.exceptions import InputError, InputTooLarge


def parse_excel(data: bytes) -> str:
    with ZipFile(BytesIO(data)) as archive:
        entries = archive.infolist()
        if (
            len(entries) > 2000
            or sum(e.file_size for e in entries) > MAX_EXPANDED_BYTES
        ):
            raise InputTooLarge("엑셀 압축 해제 한도를 초과했습니다.")
        if "xl/workbook.xml" not in archive.namelist():
            raise InputError("올바른 XLSX 파일이 아닙니다.")
    output = StringIO()
    writer = csv.writer(output, delimiter="\t", lineterminator="\n")
    workbook = load_workbook(
        BytesIO(data), read_only=True, data_only=True, keep_links=False
    )
    try:
        count = 0
        for sheet in workbook.worksheets:
            if sheet.sheet_state != "visible":
                continue
            writer.writerow(["sheet", sheet.title])
            sheet.reset_dimensions()
            for row in sheet.iter_rows(values_only=True):
                count += max(1, len(row))
                if count > MAX_CELLS:
                    raise InputTooLarge("엑셀 셀 개수 제한을 초과했습니다.")
                writer.writerow(row)
                if output.tell() > MAX_TEXT:
                    raise InputTooLarge("엑셀 텍스트 제한을 초과했습니다.")
    finally:
        workbook.close()
    return output.getvalue()
