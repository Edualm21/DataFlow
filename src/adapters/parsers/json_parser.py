import json
from typing import Any


class JsonParser:
    """Parser de arquivos JSON — implementa FileParser e FileWriter."""

    def parse(self, filepath: str) -> list[dict[str, Any]]:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            return [data]
        return []

    def get_headers(self, filepath: str) -> list[str]:
        data = self.parse(filepath)
        if data:
            return list(data[0].keys())
        return []

    def count_rows(self, filepath: str) -> int:
        return len(self.parse(filepath))

    def write(self, data: list[dict[str, Any]], filepath: str) -> None:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
