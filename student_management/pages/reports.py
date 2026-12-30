"""Reports and statistics page."""

import pandas as pd
import plotly.express as px
import streamlit as st

from student_management.models.student import STATUSES
from student_management.services import class_service, report_service, student_service


def render() -> None:
    st.title("Báo cáo & thống kê")
    class_stats = pd.DataFrame(report_service.students_by_class())
    gender_stats = pd.DataFrame(report_service.students_by_gender())
    status_stats = pd.DataFrame(report_service.students_by_status())
    if class_stats.empty:
        st.info("Chưa có dữ liệu để thống kê.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Theo lớp")
            st.plotly_chart(
                px.bar(class_stats, x="label", y="total", color="label",
                       labels={"label": "Lớp", "total": "Số sinh viên"}),
                width="stretch",
            )
        with col2:
            st.subheader("Theo giới tính")
            if not gender_stats.empty:
                st.plotly_chart(
                    px.pie(gender_stats, names="label", values="total", hole=0.5),
                    width="stretch",
                )
        st.subheader("Theo trạng thái học tập")
        if not status_stats.empty:
            st.plotly_chart(
                px.bar(status_stats, x="label", y="total", color="label",
                       labels={"label": "Trạng thái", "total": "Số sinh viên"}),
                width="stretch",
            )
    st.subheader("Tra cứu linh hoạt")
    col1, col2, col3 = st.columns([2, 1, 1])
    query = col1.text_input("Mã sinh viên hoặc họ tên")
    class_options = ["Tất cả lớp"] + [
        row["class_name"] for row in class_service.list_classes()
    ]
    selected_class = col2.selectbox("Lớp", class_options, key="report_class")
    selected_status = col3.selectbox(
        "Trạng thái", ["Tất cả trạng thái"] + list(STATUSES), key="report_status"
    )
    result = student_service.list_students(
        search=query,
        class_name="" if selected_class == "Tất cả lớp" else selected_class,
        status="" if selected_status == "Tất cả trạng thái" else selected_status,
    )
    st.caption("Tìm thấy {} sinh viên".format(len(result)))
    if result:
        st.dataframe(pd.DataFrame(result), hide_index=True, width="stretch")
