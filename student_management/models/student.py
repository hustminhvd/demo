"""Student model and shared field definitions."""

from dataclasses import dataclass
from datetime import date


STATUSES = ("Đang học", "Bảo lưu", "Đã tốt nghiệp", "Thôi học")
GENDERS = ("Nam", "Nữ", "Khác")


@dataclass(frozen=True)
class Student:
    student_id: str
    full_name: str
    date_of_birth: date
    gender: str
    class_name: str
    email: str
    phone: str
    address: str
    status: str
