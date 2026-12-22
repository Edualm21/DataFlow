from src.adapters.parsers.json_parser import JsonParser
from src.adapters.parsers.xlsx_parser import XlsxParser


class XlsxToJsonStrategy:
    """Strategy de conversão XLSX → JSON."""

    @property
    def source_format(self) -> str:
        return "xlsx"

    @property
    def target_format(self) -> str:
        return "json"

    def convert(self, input_path: str, output_path: str) -> None:
        data = XlsxParser().parse(input_path)
        JsonParser().write(data, output_path)
