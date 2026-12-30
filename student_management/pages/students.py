"""Student list, search, add, edit, delete, and Excel pages."""

from datetime import date
from zipfile import BadZipFile

from openpyxl.utils.exceptions import InvalidFileException
import pandas as pd
import streamlit as st

from student_management.models.student import GENDERS, STATUSES
from student_management.services import class_service, student_service
from student_management.utils import excel_handler


def _student_form(key: str, existing=None) -> None:
    classes = class_service.list_classes()
    class_names = [item["class_name"] for item in classes]
    if not class_names:
        st.warning("Hãy tạo lớp học trước khi thêm sinh viên.")
        return
    current_class = existing["class_name"] if existing else class_names[0]
    if current_class not in class_names:
        current_class = class_names[0]
    with st.form(key):
        if existing:
            st.text_input("Mã sinh viên", value=existing["student_id"], disabled=True)
        else:
            student_id = st.text_input("Mã sinh viên *", max_chars=30)
        full_name = st.text_input(
            "Họ và tên *", value=existing["full_name"] if existing else ""
        )
        col1, col2, col3 = st.columns(3)
        initial_date = date.fromisoformat(existing["date_of_birth"]) if existing else date(2003, 1, 1)
        dob = col1.date_input(
            "Ngày sinh", value=initial_date, min_value=date(1900, 1, 1), max_value=date.today()
        )
        gender = col2.selectbox(
            "Giới tính", GENDERS,
            index=GENDERS.index(existing["gender"]) if existing else 0,
        )
        class_name = col3.selectbox(
            "Lớp", class_names, index=class_names.index(current_class)
        )
        col4, col5 = st.columns(2)
        email = col4.text_input("Email", value=existing["email"] if existing else "")
        phone = col5.text_input("Số điện thoại", value=existing["phone"] if existing else "")
        address = st.text_input("Địa chỉ", value=existing["address"] if existing else "")
        status = st.selectbox(
            "Trạng thái", STATUSES,
            index=STATUSES.index(existing["status"]) if existing else 0,
        )
        submitted = st.form_submit_button("Lưu thông tin", type="primary")
    if submitted:
        values = {
            "student_id": existing["student_id"] if existing else student_id,
            "full_name": full_name,
            "date_of_birth": dob,
            "gender": gender,
            "class_name": class_name,
            "email": email,
            "phone": phone,
            "address": address,
            "status": status,
        }
        try:
            if existing:
                student_service.update_student(existing["student_id"], values)
                st.session_state["flash_message"] = "Đã cập nhật thông tin sinh viên."
                st.session_state.pop("editing_student", None)
            else:
                student_service.add_student(values)
                st.session_state["flash_message"] = "Đã thêm sinh viên mới."
            st.rerun()
        except ValueError as error:
            st.error(str(error))


def render() -> None:
    st.title("Quản lý sinh viên")
    tab_list, tab_add, tab_import = st.tabs(
        ["Danh sách sinh viên", "Thêm sinh viên", "Import / Export"]
    )
    with tab_list:
        classes = ["Tất cả lớp"] + [
            row["class_name"] for row in class_service.list_classes()
        ]
        col1, col2, col3 = st.columns([2, 1, 1])
        search = col1.text_input("Tìm mã sinh viên hoặc họ tên", key="student_search")
        selected_class = col2.selectbox("Lọc lớp", classes, key="student_class_filter")
        statuses = ["Tất cả trạng thái"] + list(STATUSES)
        selected_status = col3.selectbox("Lọc trạng thái", statuses, key="student_status_filter")
        students = student_service.list_students(
            search=search,
            class_name="" if selected_class == "Tất cả lớp" else selected_class,
            status="" if selected_status == "Tất cả trạng thái" else selected_status,
        )
        st.caption("Hiển thị {} sinh viên".format(len(students)))
        if students:
            frame = pd.DataFrame(students).rename(
                columns={
                    "gender": "Giới tính", "student_id": "Mã sinh viên", "full_name": "Họ và tên",
                    "date_of_birth": "Ngày sinh",
                    "class_name": "Lớp", "email": "Email", "phone": "Điện thoại",
                    "address": "Địa chỉ", "status": "Trạng thái",
                    "created_at": "Ngày tạo",
                }
            )
            st.dataframe(frame, hide_index=True, width="stretch")
            selected_id = st.selectbox(
                "Chọn sinh viên để xem / sửa / xóa",
                [row["student_id"] for row in students],
                format_func=lambda value: "{} — {}".format(
                    value, next(item["full_name"] for item in students if item["student_id"] == value)
                ),
            )
            selected = student_service.get_student(selected_id)
            edit_col, delete_col, confirm_col = st.columns([1, 1, 2])
            if edit_col.button("Sửa thông tin", key="edit_student"):
                st.session_state["editing_student"] = selected_id
                st.rerun()
            confirm_delete = confirm_col.checkbox(
                "Tôi xác nhận xóa sinh viên này",
                key="confirm_student_delete_{}".format(selected_id),
            )
            if delete_col.button(
                "Xóa sinh viên", disabled=not confirm_delete, key="delete_student"
            ):
                try:
                    student_service.delete_student(selected_id)
                    st.session_state["flash_message"] = "Đã xóa sinh viên."
                    st.rerun()
                except ValueError as error:
                    st.error(str(error))
            with st.expander("Chi tiết sinh viên"):
                st.json(selected)
        else:
            st.info("Không tìm thấy sinh viên phù hợp.")
        editing_id = st.session_state.get("editing_student")
        if editing_id:
            editing = student_service.get_student(editing_id)
            if editing:
                st.divider()
                st.subheader("Cập nhật sinh viên {}".format(editing_id))
                _student_form("edit_student_form", editing)
            else:
                st.session_state.pop("editing_student", None)
    with tab_add:
        _student_form("add_student_form")
    with tab_import:
        st.subheader("Nhập danh sách từ Excel")
        st.caption(
            "Các cột bắt buộc: student_id, full_name, date_of_birth, gender, "
            "class_name, status. Ngày sinh: YYYY-MM-DD hoặc DD/MM/YYYY."
        )
        uploaded = st.file_uploader("Chọn file .xlsx", type=["xlsx"])
        if uploaded and st.button("Kiểm tra và nhập dữ liệu", type="primary"):
            try:
                result = excel_handler.import_students(uploaded.getvalue())
                st.success("Đã nhập thành công {} sinh viên.".format(result["imported"]))
                if result["errors"]:
                    st.warning("Có {} dòng không được nhập:".format(len(result["errors"])))
                    for error in result["errors"]:
                        st.write("- " + error)
            except (BadZipFile, InvalidFileException, ValueError, ImportError) as error:
                st.error("Không thể đọc file Excel: {}".format(error))
        filtered_students = student_service.list_students(
            search=st.session_state.get("student_search", ""),
            class_name=(
                "" if st.session_state.get("student_class_filter", "Tất cả lớp") == "Tất cả lớp"
                else st.session_state["student_class_filter"]
            ),
            status=(
                "" if st.session_state.get("student_status_filter", "Tất cả trạng thái")
                == "Tất cả trạng thái" else st.session_state["student_status_filter"]
            ),
        )
        st.subheader("Xuất Excel")
        export_col1, export_col2 = st.columns(2)
        export_col1.download_button(
            "Tải toàn bộ sinh viên",
            data=excel_handler.export_students(student_service.list_students()),
            file_name="danh_sach_sinh_vien.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        export_col2.download_button(
            "Tải dữ liệu đang lọc",
            data=excel_handler.export_students(filtered_students),
            file_name="sinh_vien_dang_loc.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
