from typing import Protocol


class ConversionStrategy(Protocol):
    """Interface Strategy para conversão entre formatos."""

    @property
    def source_format(self) -> str: ...

    @property
    def target_format(self) -> str: ...

    def convert(self, input_path: str, output_path: str) -> None: ...
