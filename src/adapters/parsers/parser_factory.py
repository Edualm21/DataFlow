from src.adapters.parsers.csv_parser import CsvParser
from src.adapters.parsers.json_parser import JsonParser
from src.adapters.parsers.xlsx_parser import XlsxParser
from src.domain.exceptions import UnsupportedFormatError


class ParserFactory:
    """Factory que retorna o parser correto para cada formato."""

    _parsers = {
        "csv": CsvParser,
        "json": JsonParser,
        "xlsx": XlsxParser,
    }

    @classmethod
    def create(cls, fmt: str) -> CsvParser | JsonParser | XlsxParser:
        parser_class = cls._parsers.get(fmt.lower())
        if parser_class is None:
            raise UnsupportedFormatError(fmt)
        return parser_class()

    @classmethod
    def get_all(cls) -> dict[str, CsvParser | JsonParser | XlsxParser]:
        return {fmt: cls.create(fmt) for fmt in cls._parsers}
