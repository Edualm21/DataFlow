from enum import Enum


class FileFormat(str, Enum):
    CSV = "csv"
    JSON = "json"
    XLSX = "xlsx"

    @classmethod
    def from_extension(cls, extension: str) -> "FileFormat":
        ext = extension.lower().lstrip(".")
        try:
            return cls(ext)
        except ValueError:
            raise ValueError(f"Formato não suportado: '{ext}'. Use: {', '.join(f.value for f in cls)}")
