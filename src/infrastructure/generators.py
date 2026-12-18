from collections.abc import Generator
from typing import Any


def read_lines(filepath: str) -> Generator[str, None, None]:
    """Gerador que lê arquivo linha a linha sem carregar tudo na memória."""
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            yield line.rstrip("\n")


def batch_rows(data: list[Any], size: int = 1000) -> Generator[list[Any], None, None]:
    """Gerador que agrupa itens em batches de tamanho fixo."""
    for i in range(0, len(data), size):
        yield data[i : i + size]
