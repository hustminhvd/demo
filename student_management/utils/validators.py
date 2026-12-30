"""Input validation shared by forms and spreadsheet imports."""

import re
from datetime import date, datetime
from typing import Any, Dict, List

from student_management.models.student import GENDERS, STATUSES


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_student(values: Dict[str, Any]) -> None:
    student_id = str(values.get("student_id", "")).strip()
    full_name = str(values.get("full_name", "")).strip()
    if not student_id:
        raise ValueError("Mã sinh viên không được để trống.")
    if not full_name:
        raise ValueError("Họ và tên không được để trống.")
    email = str(values.get("email", "")).strip()
    if email and not EMAIL_PATTERN.match(email):
        raise ValueError("Email không đúng định dạng.")
    if values.get("gender") not in GENDERS:
        raise ValueError("Giới tính không hợp lệ.")
    if values.get("status") not in STATUSES:
        raise ValueError("Trạng thái học tập không hợp lệ.")
    try:
        dob = values.get("date_of_birth")
        if isinstance(dob, datetime):
            dob = dob.date()
        elif isinstance(dob, str):
            dob = date.fromisoformat(dob.strip())
        if not isinstance(dob, date):
            raise ValueError
    except (TypeError, ValueError) as error:
        raise ValueError("Ngày sinh không hợp lệ.") from error
    if dob > date.today():
        raise ValueError("Ngày sinh không thể ở trong tương lai.")
    if not str(values.get("class_name", "")).strip():
        raise ValueError("Vui lòng chọn lớp học.")


def parse_import_row(row: Dict[str, Any]) -> Dict[str, Any]:
    """Convert a normalized spreadsheet row to a validated student payload."""
    aliases = {
        "student_id": ("student_id", "ma_sinh_vien", "mã sinh viên"),
        "full_name": ("full_name", "ho_ten", "họ và tên", "họ tên"),
        "date_of_birth": ("date_of_birth", "ngay_sinh", "ngày sinh"),
        "gender": ("gender", "gioi_tinh", "giới tính"),
        "class_name": ("class_name", "lop", "lớp"),
        "email": ("email",),
        "phone": ("phone", "so_dien_thoai", "số điện thoại"),
        "address": ("address", "dia_chi", "địa chỉ"),
        "status": ("status", "trang_thai", "trạng thái"),
    }
    normalized = {str(key).strip().lower(): value for key, value in row.items()}
    payload: Dict[str, Any] = {}
    for target, candidates in aliases.items():
        value = next((normalized[key] for key in candidates if key in normalized), "")
        if value is None:
            value = ""
        payload[target] = value.strip() if isinstance(value, str) else value
    raw_date = payload["date_of_birth"]
    if isinstance(raw_date, datetime):
        payload["date_of_birth"] = raw_date.date()
    elif isinstance(raw_date, date):
        payload["date_of_birth"] = raw_date
    elif raw_date:
        try:
            payload["date_of_birth"] = date.fromisoformat(str(raw_date).strip())
        except ValueError:
            try:
                payload["date_of_birth"] = datetime.strptime(
                    str(raw_date).strip(), "%d/%m/%Y"
                ).date()
            except ValueError as error:
                raise ValueError("Ngày sinh cần theo định dạng YYYY-MM-DD hoặc DD/MM/YYYY.") from error
    validate_student(payload)
    return payload


def validate_import_rows(rows: List[Dict[str, Any]]) -> tuple:
    valid_rows: List[Dict[str, Any]] = []
    errors: List[str] = []
    seen_ids = set()
    for row_number, row in enumerate(rows, start=2):
        try:
            payload = parse_import_row(row)
            student_id = payload["student_id"].strip()
            if student_id in seen_ids:
                raise ValueError("Mã sinh viên bị trùng trong file.")
            seen_ids.add(student_id)
            valid_rows.append(payload)
        except (TypeError, ValueError) as error:
            errors.append("Dòng {}: {}".format(row_number, error))
    return valid_rows, errors
