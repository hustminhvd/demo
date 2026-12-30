"""Streamlit entry point for the student management system."""

import streamlit as st

from student_management import database
from student_management.pages import classes, dashboard, reports, students


st.set_page_config(
    page_title="Quản lý sinh viên",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

database.initialize_database()
flash_message = st.session_state.pop("flash_message", None)
if flash_message:
    st.success(flash_message)

st.markdown(
    """
    <style>
    html, body, [class*="css"] { font-family: "Segoe UI", Arial, sans-serif; }
    .stApp { background: #f6f8fc; }
    [data-testid="stSidebar"] { background: #101b35; }
    [data-testid="stSidebar"] * { color: #eef2ff; }
    .metric-card {
        background: white; padding: 20px 22px; border-radius: 14px;
        border: 1px solid #e8edf5; box-shadow: 0 3px 12px rgba(21, 40, 80, .04);
    }
    .metric-label { color: #64748b; font-size: .9rem; font-weight: 500; }
    .metric-value { font-size: 2rem; font-weight: 700; margin-top: 8px; }
    div[data-testid="stMetric"] {
        background: white; border: 1px solid #e8edf5; padding: 18px;
        border-radius: 14px;
    }
    div[data-testid="stDataFrame"] { background: white; border-radius: 12px; }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("## 🎓 EduManager")
    st.caption("HỆ THỐNG QUẢN LÝ ĐÀO TẠO")
    page = st.radio(
        "Điều hướng",
        ["Tổng quan", "Sinh viên", "Lớp học", "Báo cáo"],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("Dữ liệu được lưu cục bộ bằng SQLite.")

if page == "Tổng quan":
    dashboard.render()
elif page == "Sinh viên":
    students.render()
elif page == "Lớp học":
    classes.render()
else:
    reports.render()
