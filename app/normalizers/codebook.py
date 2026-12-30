"""Load private mappings at runtime. Do not check the source tables into Git."""

import re
from dataclasses import dataclass


def key(value: str) -> str:
    return "".join(value.upper().split())


@dataclass(frozen=True)
class Codebook:
    containers: dict[str, str]
    terminals: dict[str, str]
    carriers: dict[str, str]

    @classmethod
    def from_markdown(cls, markdown: str) -> "Codebook":
        tables = {"컨테이너 규격": {}, "터미널": {}, "선사": {}}
        table = None
        for line in markdown.splitlines():
            line = line.strip()
            if line.startswith("#"):
                table = tables.get(line.lstrip("# ").strip())
                continue
            if table is None:
                continue
            if table is tables["컨테이너 규격"] and line.startswith(chr(96)):
                for code in re.findall(r"\x60([A-Z0-9]+)\x60", line):
                    table[code] = code
            if not line.startswith("|"):
                continue
            code, *columns = [
                v.strip().strip(chr(96)) for v in line.strip("|").split("|")
            ]
            if not re.fullmatch("[A-Z0-9]+", code):
                continue
            for value in [code, *columns]:
                for alias in value.split(","):
                    normalized = key(alias)
                    if normalized and normalized != "-":
                        if table.setdefault(normalized, code) != code:
                            raise ValueError("코드표에 중복된 별칭이 있습니다.")
        if not all(tables.values()):
            raise ValueError("규격·터미널·선사 코드표를 확인하세요.")
        return cls(tables["컨테이너 규격"], tables["터미널"], tables["선사"])
