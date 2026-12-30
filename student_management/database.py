"""SQLite connection, schema creation, and first-run sample data."""

import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import Iterator, Optional


ROOT_DIR = Path(__file__).resolve().parent
DB_PATH = ROOT_DIR / "data" / "students.db"


@contextmanager
def get_connection(db_path: Optional[Path] = None) -> Iterator[sqlite3.Connection]:
    """Yield a configured connection and always close it after use."""
    path = Path(db_path) if db_path is not None else DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database(db_path: Optional[Path] = None) -> None:
    """Create tables and seed demo records only for a brand-new database file."""
    path = Path(db_path) if db_path is not None else DB_PATH
    is_new_database = not path.exists()
    with get_connection(path) as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS classes (
                class_id INTEGER PRIMARY KEY AUTOINCREMENT,
                class_name TEXT NOT NULL UNIQUE COLLATE NOCASE
            );
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                date_of_birth TEXT NOT NULL,
                gender TEXT NOT NULL CHECK (gender IN ('Nam', 'Nữ', 'Khác')),
                class_id INTEGER NOT NULL,
                email TEXT NOT NULL DEFAULT '',
                phone TEXT NOT NULL DEFAULT '',
                address TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL CHECK (
                    status IN ('Đang học', 'Bảo lưu', 'Đã tốt nghiệp', 'Thôi học')
                ),
                created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (class_id) REFERENCES classes(class_id)
                    ON UPDATE CASCADE ON DELETE RESTRICT
            );
            CREATE INDEX IF NOT EXISTS idx_students_name ON students(full_name);
            CREATE INDEX IF NOT EXISTS idx_students_class ON students(class_id);
            """
        )
        if is_new_database:
            connection.executemany(
                "INSERT INTO classes (class_name) VALUES (?)",
                [("CNTT-K20",), ("QTKD-K20",), ("KETOAN-K20",)],
            )
            class_rows = connection.execute(
                "SELECT class_id, class_name FROM classes"
            ).fetchall()
            class_ids = {row["class_name"]: row["class_id"] for row in class_rows}
            names = [
                "Nguyễn Minh Anh", "Trần Quốc Bảo", "Lê Ngọc Chi", "Phạm Gia Huy",
                "Hoàng Thu Hà", "Vũ Đức Long", "Đặng Khánh Linh", "Bùi Tuấn Kiệt",
                "Đỗ Phương Mai", "Hồ Nhật Nam", "Nguyễn Hà My", "Trần Minh Quân",
                "Lê Thanh Tâm", "Phạm Hoài Thương", "Hoàng Anh Tuấn", "Vũ Thảo Vy",
                "Đặng Thành Đạt", "Bùi Ngọc Ánh", "Đỗ Hải Đăng", "Hồ Bảo Trân",
                "Nguyễn Đức Anh", "Trần Khánh An", "Lê Quỳnh Hoa", "Phạm Quốc Khánh",
                "Hoàng Mai Phương", "Vũ Thanh Sơn", "Đặng Bảo Ngọc", "Bùi Minh Nhật",
                "Đỗ Thùy Dung", "Hồ Gia Bảo",
            ]
            statuses = ("Đang học", "Đang học", "Đang học", "Bảo lưu", "Đã tốt nghiệp")
            records = []
            class_names = tuple(class_ids)
            for index, full_name in enumerate(names):
                class_name = class_names[index % len(class_names)]
                records.append(
                    (
                        "SV{:04d}".format(index + 1),
                        full_name,
                        date(2002 + index % 4, 1 + index % 12, 1 + index % 27).isoformat(),
                        ("Nam", "Nữ", "Khác")[index % 2],
                        class_ids[class_name],
                        "sv{:02d}@example.edu.vn".format(index + 1),
                        "09{:08d}".format(10000000 + index),
                        "Việt Nam",
                        statuses[index % len(statuses)],
                    )
                )
            connection.executemany(
                """
                INSERT INTO students (
                    student_id, full_name, date_of_birth, gender, class_id,
                    email, phone, address, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                records,
            )


if __name__ == "__main__":
    initialize_database()
    print("Database ready: {}".format(DB_PATH))
