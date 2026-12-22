import csv
from typing import Any

from src.infrastructure.generators import read_lines


class CsvParser:
    """Parser de arquivos CSV — implementa FileParser e FileWriter."""

    def parse(self, filepath: str) -> list[dict[str, Any]]:
        with open(filepath, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            return list(reader)

    def get_headers(self, filepath: str) -> list[str]:
        first_line = next(read_lines(filepath), "")
        return [h.strip() for h in first_line.split(",")]

    def count_rows(self, filepath: str) -> int:
        count = 0
        for _ in read_lines(filepath):
            count += 1
        return max(0, count - 1)

    def write(self, data: list[dict[str, Any]], filepath: str) -> None:
        if not data:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write("")
            return

        fieldnames = list(data[0].keys())
        with open(filepath, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
