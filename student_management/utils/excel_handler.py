"""Excel import and export utilities."""

from io import BytesIO
from typing import Any, Dict, List

import pandas as pd

from student_management.services import student_service
from student_management.utils.validators import validate_import_rows


EXPORT_COLUMNS = [
    "student_id", "full_name", "date_of_birth", "gender", "class_name",
    "email", "phone", "address", "status", "created_at",
]


def export_students(students: List[Dict[str, Any]]) -> bytes:
    frame = pd.DataFrame(students, columns=EXPORT_COLUMNS)
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        frame.to_excel(writer, index=False, sheet_name="Sinh vien")
    return output.getvalue()


def import_students(file_bytes: bytes) -> Dict[str, Any]:
    frame = pd.read_excel(BytesIO(file_bytes), engine="openpyxl")
    if frame.empty and len(frame.columns) == 0:
        raise ValueError("File Excel không có tiêu đề cột.")
    rows = frame.astype(object).where(pd.notna(frame), None).to_dict(orient="records")
    valid_rows, errors = validate_import_rows(rows)
    imported = 0
    for payload in valid_rows:
        try:
            student_service.add_student(payload)
            imported += 1
        except ValueError as error:
            errors.append("Mã {}: {}".format(payload["student_id"], error))
    return {"imported": imported, "errors": errors}
