from typing import Any

from openpyxl import Workbook, load_workbook


class XlsxParser:
    """Parser de arquivos XLSX (openpyxl) — implementa FileParser e FileWriter."""

    def parse(self, filepath: str) -> list[dict[str, Any]]:
        wb = load_workbook(filepath, read_only=True, data_only=True)
        ws = wb.active
        if ws is None:
            wb.close()
            return []

        rows = list(ws.iter_rows(values_only=True))
        wb.close()

        if not rows:
            return []

        headers = [str(h) if h is not None else f"col_{i}" for i, h in enumerate(rows[0])]
        return [dict(zip(headers, row)) for row in rows[1:]]

    def get_headers(self, filepath: str) -> list[str]:
        wb = load_workbook(filepath, read_only=True, data_only=True)
        ws = wb.active
        if ws is None:
            wb.close()
            return []

        first_row = next(ws.iter_rows(min_row=1, max_row=1, values_only=True), ())
        wb.close()
        return [str(h) if h is not None else "" for h in first_row]

    def count_rows(self, filepath: str) -> int:
        wb = load_workbook(filepath, read_only=True, data_only=True)
        ws = wb.active
        if ws is None:
            wb.close()
            return 0
        count = sum(1 for _ in ws.iter_rows(min_row=2, values_only=True))
        wb.close()
        return count

    def write(self, data: list[dict[str, Any]], filepath: str) -> None:
        wb = Workbook()
        ws = wb.active

        if data:
            headers = list(data[0].keys())
            ws.append(headers)
            for row in data:
                ws.append([row.get(h) for h in headers])

        wb.save(filepath)
        wb.close()
