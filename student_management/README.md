# Hệ thống quản lý sinh viên

Ứng dụng quản lý sinh viên chạy cục bộ bằng Python, Streamlit và SQLite. Không
cần database cloud hay API bên ngoài. Database mặc định được tạo tại
`student_management/data/students.db`.

## Yêu cầu

- Python 3.11 trở lên
- Windows, macOS hoặc Linux

## Cài đặt và chạy

Mở terminal tại thư mục chứa `student_management`, sau đó chạy:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r student_management\requirements.txt
streamlit run student_management\app.py
```

Ứng dụng tự mở trong trình duyệt tại địa chỉ được Streamlit hiển thị. Trên
macOS/Linux, thay lệnh kích hoạt bằng `source .venv/bin/activate`.

## Chức năng

- Dashboard: số lượng sinh viên, lớp, đang học, tốt nghiệp và biểu đồ phân bố.
- Sinh viên: thêm, tìm kiếm, lọc, xem, sửa, xóa có xác nhận.
- Lớp học: tạo, đổi tên, thống kê, xem thành viên; chỉ xóa lớp trống.
- Import `.xlsx`: cột tối thiểu `student_id`, `full_name`, `date_of_birth`,
  `gender`, `class_name`, `status`. Email, phone và address không bắt buộc.
  Ngày sinh hỗ trợ `YYYY-MM-DD` và `DD/MM/YYYY`; lỗi/trùng mã được báo theo dòng.
- Export Excel: tải toàn bộ danh sách hoặc dữ liệu theo bộ lọc.
- Báo cáo: thống kê theo lớp, giới tính, trạng thái và tra cứu linh hoạt.

Database mới sẽ được tạo kèm 3 lớp và 30 sinh viên mẫu. Dữ liệu mẫu không được
chèn lại khi file database đã tồn tại. Sao lưu dữ liệu bằng cách sao chép
`student_management/data/students.db` khi ứng dụng đã dừng.

## Cấu trúc

```text
student_management/
├── app.py
├── database.py
├── models/
├── services/
├── pages/
├── utils/
├── data/
└── requirements.txt
```
