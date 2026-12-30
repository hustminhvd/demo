"""Class management operations."""

import sqlite3
from typing import Any, Dict, List

from student_management import database


def list_classes() -> List[Dict[str, Any]]:
    with database.get_connection() as connection:
        rows = connection.execute(
            """
            SELECT c.class_id, c.class_name, COUNT(s.student_id) AS student_count
            FROM classes c LEFT JOIN students s ON s.class_id = c.class_id
            GROUP BY c.class_id, c.class_name
            ORDER BY c.class_name
            """
        ).fetchall()
    return [dict(row) for row in rows]


def add_class(class_name: str) -> None:
    name = class_name.strip()
    if not name:
        raise ValueError("Tên lớp không được để trống.")
    try:
        with database.get_connection() as connection:
            connection.execute("INSERT INTO classes (class_name) VALUES (?)", (name,))
    except sqlite3.IntegrityError as error:
        raise ValueError("Tên lớp đã tồn tại.") from error


def rename_class(class_id: int, class_name: str) -> None:
    name = class_name.strip()
    if not name:
        raise ValueError("Tên lớp không được để trống.")
    try:
        with database.get_connection() as connection:
            result = connection.execute(
                "UPDATE classes SET class_name = ? WHERE class_id = ?",
                (name, class_id),
            )
            if result.rowcount == 0:
                raise ValueError("Không tìm thấy lớp cần cập nhật.")
    except sqlite3.IntegrityError as error:
        raise ValueError("Tên lớp đã tồn tại.") from error


def delete_class(class_id: int) -> None:
    try:
        with database.get_connection() as connection:
            result = connection.execute(
                "DELETE FROM classes WHERE class_id = ?", (class_id,)
            )
            if result.rowcount == 0:
                raise ValueError("Không tìm thấy lớp cần xóa.")
    except sqlite3.IntegrityError as error:
        raise ValueError("Không thể xóa lớp đang có sinh viên.") from error
