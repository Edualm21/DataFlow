from src.adapters.parsers.csv_parser import CsvParser
from src.adapters.parsers.json_parser import JsonParser


class CsvToJsonStrategy:
    """Strategy de conversão CSV → JSON."""

    @property
    def source_format(self) -> str:
        return "csv"

    @property
    def target_format(self) -> str:
        return "json"

    def convert(self, input_path: str, output_path: str) -> None:
        data = CsvParser().parse(input_path)
        JsonParser().write(data, output_path)
