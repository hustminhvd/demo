"""Aggregated reporting queries."""

from typing import Any, Dict, List

from student_management import database


def get_dashboard_summary() -> Dict[str, int]:
    with database.get_connection() as connection:
        totals = connection.execute(
            """
            SELECT COUNT(*) AS total,
                   SUM(CASE WHEN status = 'Đang học' THEN 1 ELSE 0 END) AS studying,
                   SUM(CASE WHEN status = 'Đã tốt nghiệp' THEN 1 ELSE 0 END) AS graduated
            FROM students
            """
        ).fetchone()
        class_count = connection.execute("SELECT COUNT(*) FROM classes").fetchone()[0]
    return {
        "students": int(totals["total"] or 0),
        "classes": int(class_count),
        "studying": int(totals["studying"] or 0),
        "graduated": int(totals["graduated"] or 0),
    }


def _group_count(column: str) -> List[Dict[str, Any]]:
    allowed_columns = {"class_name", "gender", "status"}
    if column not in allowed_columns:
        raise ValueError("Trường thống kê không hợp lệ.")
    with database.get_connection() as connection:
        rows = connection.execute(
            """
            SELECT {column} AS label, COUNT(*) AS total FROM {from_clause}
            GROUP BY {column} ORDER BY total DESC, label
            """.format(
                column="c.class_name" if column == "class_name" else "s." + column,
                from_clause="students s JOIN classes c ON c.class_id = s.class_id"
                if column == "class_name"
                else "students s",
            )
        ).fetchall()
    return [dict(row) for row in rows]


def students_by_class() -> List[Dict[str, Any]]:
    return _group_count("class_name")


def students_by_gender() -> List[Dict[str, Any]]:
    return _group_count("gender")


def students_by_status() -> List[Dict[str, Any]]:
    return _group_count("status")
