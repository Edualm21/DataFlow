from src.adapters.parsers.csv_parser import CsvParser
from src.adapters.parsers.xlsx_parser import XlsxParser


class CsvToXlsxStrategy:
    """Strategy de conversão CSV → XLSX."""

    @property
    def source_format(self) -> str:
        return "csv"

    @property
    def target_format(self) -> str:
        return "xlsx"

    def convert(self, input_path: str, output_path: str) -> None:
        data = CsvParser().parse(input_path)
        XlsxParser().write(data, output_path)
