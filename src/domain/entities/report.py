from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class ColumnStats:
    name: str
    dtype: str
    null_count: int = 0
    unique_count: int = 0
    min_value: str | None = None
    max_value: str | None = None


@dataclass
class Report:
    file_id: str
    row_count: int
    column_count: int
    columns: list[ColumnStats] = field(default_factory=list)
    file_size_bytes: int = 0
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
