from src.adapters.parsers.csv_parser import CsvParser
from src.adapters.parsers.json_parser import JsonParser


class JsonToCsvStrategy:
    """Strategy de conversão JSON → CSV."""

    @property
    def source_format(self) -> str:
        return "json"

    @property
    def target_format(self) -> str:
        return "csv"

    def convert(self, input_path: str, output_path: str) -> None:
        data = JsonParser().parse(input_path)
        CsvParser().write(data, output_path)
