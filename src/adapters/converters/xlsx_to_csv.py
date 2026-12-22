from src.adapters.parsers.csv_parser import CsvParser
from src.adapters.parsers.xlsx_parser import XlsxParser


class XlsxToCsvStrategy:
    """Strategy de conversão XLSX → CSV."""

    @property
    def source_format(self) -> str:
        return "xlsx"

    @property
    def target_format(self) -> str:
        return "csv"

    def convert(self, input_path: str, output_path: str) -> None:
        data = XlsxParser().parse(input_path)
        CsvParser().write(data, output_path)
