"""Focused tests for database creation and core service behavior."""

import tempfile
import unittest
from datetime import date
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from student_management import database
from student_management.services import class_service, report_service, student_service
from student_management.utils.excel_handler import export_students, import_students


class StudentServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"
        database.initialize_database(self.db_path)
        self.database_patch = patch.object(database, "DB_PATH", self.db_path)
        self.database_patch.start()

    def tearDown(self):
        self.database_patch.stop()
        self.temp_dir.cleanup()

    def test_seed_counts_are_correct_and_not_repeated(self):
        self.assertEqual(len(student_service.list_students()), 30)
        self.assertEqual(len(class_service.list_classes()), 3)
        for grouping in (
            report_service.students_by_class(),
            report_service.students_by_gender(),
            report_service.students_by_status(),
        ):
            self.assertEqual(sum(row["total"] for row in grouping), 30)
        database.initialize_database(self.db_path)
        self.assertEqual(len(student_service.list_students()), 30)

    def test_crud_validation_class_protection_and_summary(self):
        payload = {
            "student_id": "SV-TEST",
            "full_name": "Nguyễn Kiểm Thử",
            "date_of_birth": "2004-05-10",
            "gender": "Nữ",
            "class_name": "CNTT-K20",
            "email": "test@example.edu.vn",
            "phone": "",
            "address": "",
            "status": "Đang học",
        }
        student_service.add_student(payload)
        with self.assertRaisesRegex(ValueError, "đã tồn tại"):
            student_service.add_student(payload)
        with self.assertRaisesRegex(ValueError, "Email"):
            student_service.add_student(dict(payload, student_id="SV-BAD", email="bad"))
        student_service.update_student(
            "SV-TEST", dict(payload, full_name="Tên đã sửa", status="Bảo lưu")
        )
        self.assertEqual(student_service.get_student("SV-TEST")["full_name"], "Tên đã sửa")
        self.assertEqual(
            len(student_service.list_students(search="SV-TEST", status="Bảo lưu")), 1
        )
        self.assertEqual(report_service.get_dashboard_summary()["students"], 31)
        with self.assertRaisesRegex(ValueError, "(?i)không thể xóa"):
            class_service.delete_class(
                next(row["class_id"] for row in class_service.list_classes()
                     if row["class_name"] == "CNTT-K20")
            )
        student_service.delete_student("SV-TEST")
        self.assertIsNone(student_service.get_student("SV-TEST"))

    def test_excel_import_accepts_valid_row_and_reports_duplicate(self):
        rows = [
            {
                "student_id": "SV-IMPORT",
                "full_name": "Sinh viên nhập Excel",
                "date_of_birth": date(2004, 3, 12),
                "gender": "Nam",
                "class_name": "QTKD-K20",
                "email": "",
                "phone": "",
                "address": "",
                "status": "Đang học",
            },
        ]
        output = BytesIO()
        pd.DataFrame(rows * 2).to_excel(output, index=False, engine="openpyxl")
        result = import_students(output.getvalue())
        self.assertEqual(result["imported"], 1)
        self.assertEqual(len(result["errors"]), 1)
        self.assertIn("trùng trong file", result["errors"][0])
        imported = student_service.get_student("SV-IMPORT")
        self.assertEqual(imported["class_name"], "QTKD-K20")
        exported = pd.read_excel(BytesIO(export_students([imported])), engine="openpyxl")
        self.assertEqual(exported.loc[0, "student_id"], "SV-IMPORT")


if __name__ == "__main__":
    unittest.main()
