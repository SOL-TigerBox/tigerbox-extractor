from dataclasses import dataclass, field

from app.schemas.enums import FileType


@dataclass(frozen=True)
class Attachment:
    filename: str
    content: bytes = field(repr=False)


@dataclass(frozen=True)
class ParsedFile:
    source: Attachment
    file_type: FileType
    text: str = field(default="", repr=False)


@dataclass(frozen=True)
class PreparedInput:
    # Channel codes are supplied by the caller and not inferred from file names.
    channel: str
    text: str = field(repr=False)
    files: tuple[ParsedFile, ...]
