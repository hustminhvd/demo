"""Dashboard page."""

import pandas as pd
import plotly.express as px
import streamlit as st

from student_management.services import report_service, student_service


def render() -> None:
    st.title("Tổng quan")
    st.caption("Tình hình dữ liệu sinh viên được cập nhật trực tiếp từ hệ thống.")
    summary = report_service.get_dashboard_summary()
    columns = st.columns(4)
    cards = [
        ("Tổng sinh viên", summary["students"], "#2563eb"),
        ("Tổng lớp học", summary["classes"], "#7c3aed"),
        ("Đang học", summary["studying"], "#059669"),
        ("Đã tốt nghiệp", summary["graduated"], "#d97706"),
    ]
    for column, (label, value, color) in zip(columns, cards):
        column.markdown(
            '<div class="metric-card"><div class="metric-label">{}</div>'
            '<div class="metric-value" style="color:{}">{:,}</div></div>'.format(
                label, color, value
            ),
            unsafe_allow_html=True,
        )
    left, right = st.columns(2)
    by_class = pd.DataFrame(report_service.students_by_class())
    by_gender = pd.DataFrame(report_service.students_by_gender())
    with left:
        st.subheader("Sinh viên theo lớp")
        if not by_class.empty:
            st.plotly_chart(
                px.bar(by_class, x="label", y="total", color="label",
                       labels={"label": "Lớp", "total": "Số sinh viên"}),
                width="stretch",
            )
        else:
            st.info("Chưa có dữ liệu lớp học.")
    with right:
        st.subheader("Phân bố giới tính")
        if not by_gender.empty:
            st.plotly_chart(
                px.pie(by_gender, names="label", values="total", hole=0.55,
                       color_discrete_sequence=["#2563eb", "#ec4899", "#8b5cf6"]),
                width="stretch",
            )
        else:
            st.info("Chưa có dữ liệu sinh viên.")
    st.subheader("Sinh viên mới thêm")
    recent = student_service.list_students(limit=8)
    if recent:
        st.dataframe(pd.DataFrame(recent), hide_index=True, width="stretch")
    else:
        st.info("Chưa có sinh viên.")
