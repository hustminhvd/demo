"""Class management page."""

import pandas as pd
import streamlit as st

from student_management.services import class_service, student_service


def render() -> None:
    st.title("Quản lý lớp học")
    add_col, button_col = st.columns([3, 1])
    with add_col:
        new_name = st.text_input("Tên lớp mới", key="new_class_name")
    if button_col.button("Thêm lớp", type="primary"):
        try:
            class_service.add_class(new_name)
            st.session_state["flash_message"] = "Đã thêm lớp học."
            st.rerun()
        except ValueError as error:
            st.error(str(error))
    classes = class_service.list_classes()
    if not classes:
        st.info("Chưa có lớp học.")
        return
    st.dataframe(
        pd.DataFrame(classes).rename(
            columns={"class_name": "Tên lớp", "student_count": "Số sinh viên"}
        ).drop(columns=["class_id"]),
        hide_index=True,
        width="stretch",
    )
    names = {item["class_id"]: item["class_name"] for item in classes}
    selected_id = st.selectbox(
        "Chọn lớp cần xem hoặc chỉnh sửa", list(names),
        format_func=lambda class_id: names[class_id],
    )
    selected = next(item for item in classes if item["class_id"] == selected_id)
    with st.expander("Đổi tên lớp"):
        updated_name = st.text_input(
            "Tên lớp", value=selected["class_name"],
            key="rename_class_name_{}".format(selected_id),
        )
        if st.button("Lưu tên lớp"):
            try:
                class_service.rename_class(selected_id, updated_name)
                st.session_state["flash_message"] = "Đã cập nhật tên lớp."
                st.rerun()
            except ValueError as error:
                st.error(str(error))
    st.subheader("Sinh viên lớp {}".format(selected["class_name"]))
    members = student_service.list_students(class_name=selected["class_name"])
    if members:
        st.dataframe(
            pd.DataFrame(members)[
                ["student_id", "full_name", "gender", "email", "status"]
            ].rename(
                columns={
                    "student_id": "Mã sinh viên", "full_name": "Họ và tên",
                    "gender": "Giới tính", "email": "Email", "status": "Trạng thái",
                }
            ),
            hide_index=True,
            width="stretch",
        )
    else:
        st.info("Lớp hiện chưa có sinh viên.")
    if selected["student_count"] == 0:
        confirmed = st.checkbox(
            "Xác nhận xóa lớp {}".format(selected["class_name"]),
            key="confirm_class_delete_{}".format(selected_id),
        )
        if st.button("Xóa lớp", disabled=not confirmed):
            try:
                class_service.delete_class(selected_id)
                st.session_state["flash_message"] = "Đã xóa lớp."
                st.rerun()
            except ValueError as error:
                st.error(str(error))
    else:
        st.caption("Chỉ có thể xóa lớp khi không còn sinh viên thuộc lớp.")
