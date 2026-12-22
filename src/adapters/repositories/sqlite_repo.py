import sqlite3
from datetime import datetime, timezone

from src.domain.entities.file_record import FileRecord
from src.domain.entities.processing_job import ProcessingJob
from src.domain.value_objects.file_format import FileFormat
from src.domain.value_objects.job_status import JobStatus


class SQLiteFileRepository:
    """Repositório SQLite para FileRecord (LSP — substituível por InMemory)."""

    def __init__(self, db_path: str = "dataflow.db") -> None:
        self._db_path = db_path
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        return sqlite3.connect(self._db_path)

    def _init_db(self) -> None:
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS files (
                    id TEXT PRIMARY KEY,
                    filename TEXT NOT NULL,
                    format TEXT NOT NULL,
                    size_bytes INTEGER NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    storage_path TEXT DEFAULT '',
                    row_count INTEGER,
                    column_count INTEGER,
                    created_at TEXT NOT NULL
                )
            """)

    def save(self, file_record: FileRecord) -> None:
        with self._get_connection() as conn:
            conn.execute(
                "INSERT INTO files VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                self._to_row(file_record),
            )

    def get_by_id(self, file_id: str) -> FileRecord | None:
        with self._get_connection() as conn:
            row = conn.execute("SELECT * FROM files WHERE id = ?", (file_id,)).fetchone()
        return self._from_row(row) if row else None

    def list_all(self) -> list[FileRecord]:
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM files ORDER BY created_at DESC").fetchall()
        return [self._from_row(r) for r in rows]

    def update(self, file_record: FileRecord) -> None:
        with self._get_connection() as conn:
            conn.execute(
                """UPDATE files SET filename=?, format=?, size_bytes=?, status=?,
                   storage_path=?, row_count=?, column_count=?, created_at=? WHERE id=?""",
                (
                    file_record.filename,
                    file_record.format.value,
                    file_record.size_bytes,
                    file_record.status.value,
                    file_record.storage_path,
                    file_record.row_count,
                    file_record.column_count,
                    file_record.created_at.isoformat(),
                    file_record.id,
                ),
            )

    def delete(self, file_id: str) -> None:
        with self._get_connection() as conn:
            conn.execute("DELETE FROM files WHERE id = ?", (file_id,))

    def filter_by_format(self, fmt: str) -> list[FileRecord]:
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM files WHERE format = ?", (fmt,)).fetchall()
        return [self._from_row(r) for r in rows]

    def filter_by_status(self, status: str) -> list[FileRecord]:
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM files WHERE status = ?", (status,)).fetchall()
        return [self._from_row(r) for r in rows]

    @staticmethod
    def _to_row(f: FileRecord) -> tuple:
        return (
            f.id, f.filename, f.format.value, f.size_bytes, f.status.value,
            f.storage_path, f.row_count, f.column_count, f.created_at.isoformat(),
        )

    @staticmethod
    def _from_row(row: tuple) -> FileRecord:
        return FileRecord(
            id=row[0],
            filename=row[1],
            format=FileFormat(row[2]),
            size_bytes=row[3],
            status=JobStatus(row[4]),
            storage_path=row[5],
            row_count=row[6],
            column_count=row[7],
            created_at=datetime.fromisoformat(row[8]),
        )


class SQLiteJobRepository:
    """Repositório SQLite para ProcessingJob."""

    def __init__(self, db_path: str = "dataflow.db") -> None:
        self._db_path = db_path
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        return sqlite3.connect(self._db_path)

    def _init_db(self) -> None:
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS jobs (
                    id TEXT PRIMARY KEY,
                    file_id TEXT NOT NULL,
                    job_type TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    source_format TEXT,
                    target_format TEXT,
                    created_at TEXT NOT NULL,
                    completed_at TEXT,
                    error_message TEXT,
                    result_path TEXT
                )
            """)

    def save(self, job: ProcessingJob) -> None:
        with self._get_connection() as conn:
            conn.execute(
                "INSERT INTO jobs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                self._to_row(job),
            )

    def get_by_id(self, job_id: str) -> ProcessingJob | None:
        with self._get_connection() as conn:
            row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        return self._from_row(row) if row else None

    def list_by_file(self, file_id: str) -> list[ProcessingJob]:
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM jobs WHERE file_id = ? ORDER BY created_at DESC",
                (file_id,),
            ).fetchall()
        return [self._from_row(r) for r in rows]

    def update(self, job: ProcessingJob) -> None:
        with self._get_connection() as conn:
            conn.execute(
                """UPDATE jobs SET file_id=?, job_type=?, status=?, source_format=?,
                   target_format=?, created_at=?, completed_at=?, error_message=?,
                   result_path=? WHERE id=?""",
                (
                    job.file_id, job.job_type, job.status.value,
                    job.source_format.value if job.source_format else None,
                    job.target_format.value if job.target_format else None,
                    job.created_at.isoformat(),
                    job.completed_at.isoformat() if job.completed_at else None,
                    job.error_message, job.result_path, job.id,
                ),
            )

    @staticmethod
    def _to_row(j: ProcessingJob) -> tuple:
        return (
            j.id, j.file_id, j.job_type, j.status.value,
            j.source_format.value if j.source_format else None,
            j.target_format.value if j.target_format else None,
            j.created_at.isoformat(),
            j.completed_at.isoformat() if j.completed_at else None,
            j.error_message, j.result_path,
        )

    @staticmethod
    def _from_row(row: tuple) -> ProcessingJob:
        return ProcessingJob(
            id=row[0],
            file_id=row[1],
            job_type=row[2],
            status=JobStatus(row[3]),
            source_format=FileFormat(row[4]) if row[4] else None,
            target_format=FileFormat(row[5]) if row[5] else None,
            created_at=datetime.fromisoformat(row[6]),
            completed_at=datetime.fromisoformat(row[7]) if row[7] else None,
            error_message=row[8],
            result_path=row[9],
        )
