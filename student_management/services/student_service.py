"""Student CRUD and query operations."""

import sqlite3
from datetime import date
from typing import Any, Dict, List, Optional

from student_management import database
from student_management.utils.validators import validate_student


STUDENT_SELECT = """
    SELECT s.student_id, s.full_name, s.date_of_birth, s.gender,
           c.class_name, s.email, s.phone, s.address, s.status, s.created_at
    FROM students s JOIN classes c ON c.class_id = s.class_id
"""


def list_students(
    search: str = "",
    class_name: str = "",
    status: str = "",
    limit: Optional[int] = None,
) -> List[Dict[str, Any]]:
    query = STUDENT_SELECT + " WHERE 1 = 1"
    parameters: List[Any] = []
    if search.strip():
        query += " AND (s.student_id LIKE ? OR s.full_name LIKE ?)"
        pattern = "%{}%".format(search.strip())
        parameters.extend((pattern, pattern))
    if class_name:
        query += " AND c.class_name = ?"
        parameters.append(class_name)
    if status:
        query += " AND s.status = ?"
        parameters.append(status)
    query += " ORDER BY s.created_at DESC, s.student_id"
    if limit is not None:
        query += " LIMIT ?"
        parameters.append(max(1, int(limit)))
    with database.get_connection() as connection:
        return [dict(row) for row in connection.execute(query, parameters).fetchall()]


def get_student(student_id: str) -> Optional[Dict[str, Any]]:
    with database.get_connection() as connection:
        row = connection.execute(
            STUDENT_SELECT + " WHERE s.student_id = ?", (student_id,)
        ).fetchone()
    return dict(row) if row else None


def _class_id(connection: sqlite3.Connection, class_name: str) -> int:
    row = connection.execute(
        "SELECT class_id FROM classes WHERE class_name = ?", (class_name,)
    ).fetchone()
    if row is None:
        raise ValueError("Lớp học không tồn tại. Vui lòng chọn lớp hợp lệ.")
    return int(row["class_id"])


def add_student(values: Dict[str, Any]) -> None:
    validate_student(values)
    try:
        with database.get_connection() as connection:
            class_id = _class_id(connection, str(values["class_name"]))
            connection.execute(
                """
                INSERT INTO students (
                    student_id, full_name, date_of_birth, gender, class_id,
                    email, phone, address, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    values["student_id"].strip(),
                    values["full_name"].strip(),
                    _date_text(values["date_of_birth"]),
                    values["gender"],
                    class_id,
                    values.get("email", "").strip(),
                    values.get("phone", "").strip(),
                    values.get("address", "").strip(),
                    values["status"],
                ),
            )
    except sqlite3.IntegrityError as error:
        if "students.student_id" in str(error):
            raise ValueError("Mã sinh viên đã tồn tại.") from error
        raise ValueError("Dữ liệu không hợp lệ hoặc lớp không tồn tại.") from error


def update_student(student_id: str, values: Dict[str, Any]) -> None:
    validate_student(values)
    try:
        with database.get_connection() as connection:
            class_id = _class_id(connection, str(values["class_name"]))
            result = connection.execute(
                """
                UPDATE students SET
                    full_name = ?, date_of_birth = ?, gender = ?, class_id = ?,
                    email = ?, phone = ?, address = ?, status = ?
                WHERE student_id = ?
                """,
                (
                    values["full_name"].strip(),
                    _date_text(values["date_of_birth"]),
                    values["gender"],
                    class_id,
                    values.get("email", "").strip(),
                    values.get("phone", "").strip(),
                    values.get("address", "").strip(),
                    values["status"],
                    student_id,
                ),
            )
            if result.rowcount == 0:
                raise ValueError("Không tìm thấy sinh viên cần cập nhật.")
    except sqlite3.IntegrityError as error:
        raise ValueError("Dữ liệu không hợp lệ.") from error


def delete_student(student_id: str) -> None:
    with database.get_connection() as connection:
        result = connection.execute(
            "DELETE FROM students WHERE student_id = ?", (student_id,)
        )
        if result.rowcount == 0:
            raise ValueError("Không tìm thấy sinh viên cần xóa.")


def _date_text(value: Any) -> str:
    if isinstance(value, date):
        return value.isoformat()
    return str(value)
