from typing import Protocol


class FileParser(Protocol):
    """Interface para leitura de arquivos em diferentes formatos (ISP — interface segregada para leitura)."""

    def parse(self, filepath: str) -> list[dict]: ...

    def get_headers(self, filepath: str) -> list[str]: ...

    def count_rows(self, filepath: str) -> int: ...


class FileWriter(Protocol):
    """Interface segregada para escrita (ISP — quem só lê não precisa desta)."""

    def write(self, data: list[dict], filepath: str) -> None: ...
