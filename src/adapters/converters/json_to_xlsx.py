from src.adapters.parsers.json_parser import JsonParser
from src.adapters.parsers.xlsx_parser import XlsxParser


class JsonToXlsxStrategy:
    """Strategy de conversão JSON → XLSX."""

    @property
    def source_format(self) -> str:
        return "json"

    @property
    def target_format(self) -> str:
        return "xlsx"

    def convert(self, input_path: str, output_path: str) -> None:
        data = JsonParser().parse(input_path)
        XlsxParser().write(data, output_path)
