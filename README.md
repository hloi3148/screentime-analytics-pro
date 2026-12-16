ScreenTime Analytics Pro — Python & Streamlit

Ứng dụng web phân tích thời gian sử dụng điện thoại được phát triển bằng ngôn ngữ Python và thư viện Streamlit, kết hợp Pandas, Plotly Express và NumPy để trực quan hóa thói quen sử dụng thiết bị số.

**1. Giới thiệu tổng quan

Ứng dụng cung cấp một bảng điều khiển (Dashboard) tương tác giúp người dùng theo dõi, thống kê và đánh giá thời gian sử dụng các ứng dụng trên điện thoại theo từng ngày và khung giờ (0h – 23h).

Dự án tập trung vào:

Thiết kế giao diện web tương tác nhanh chóng bằng các thành phần của Streamlit (sidebar, columns, metric, tabs, dataframe).

Xử lý, làm sạch và tổng hợp dữ liệu dạng bảng bằng Pandas (groupby, pivot_table, pd.to_datetime).

Trực quan hóa dữ liệu đa chiều bằng biểu đồ tương tác Plotly Express.

Tối ưu hóa hiệu năng đọc dữ liệu nhờ cơ chế lưu đệm @st.cache_data.

**2. Tính năng chính

Nạp dữ liệu linh hoạt: Hỗ trợ tải lên tệp dữ liệu cá nhân chuẩn .csv (utf-8-sig) hoặc tự động sinh dữ liệu mẫu 14 ngày nếu chưa có tệp.

Kiểm tra & Chuẩn hóa tự động: Xác thực đủ 5 cột dữ liệu bắt buộc, trích xuất thứ trong tuần (Thứ 2 – Chủ Nhật) và phân loại Ngày thường / Cuối tuần.

Bộ lọc đa chiều (Sidebar): Lọc dữ liệu thời gian thực theo khoảng ngày, loại ngày, nhóm ứng dụng và thanh trượt thiết lập mục tiêu giới hạn (1.0 – 12.0 giờ/ngày).

Hệ thống KPI & Cảnh báo thức khuya: Hiển thị 4 thẻ chỉ số tổng quan (Tổng thời gian, Trung bình/ngày, Số ngày vượt ngưỡng, Ứng dụng dùng nhiều nhất). Tự động đổi màu Đỏ/Xanh theo ngưỡng mục tiêu và bật cảnh báo vàng khi tỷ lệ sử dụng ban đêm (23h – 4h sáng) vượt mức 15%.

Phân tích chuyên sâu qua 3 Tabs:

Tab 1 – Tổng quan & Xu hướng: Biểu đồ cột chồng theo ngày kèm vạch mục tiêu đỏ, biểu đồ tròn Donut tỷ trọng danh mục và biểu đồ cột ngang Top 10 ứng dụng.

Tab 2 – Thói quen & Giờ giấc: Bản đồ nhiệt mật độ sử dụng theo Thứ × Khung giờ (0h – 23h) và biểu đồ miền phân bổ trung bình phút/ngày.

Tab 3 – Dữ liệu chi tiết: Ô tìm kiếm nhanh theo tên ứng dụng, bảng dữ liệu chi tiết và nút tải xuống tệp .csv đã lọc.

**3. Cấu trúc thư mục dự án

screentime-analytics-pro/

├── app_pro.py                      # Mã nguồn chính xử lý dữ liệu và giao diện Streamlit

├── du_lieu_mau_dien_thoai.csv      # Tệp dữ liệu nhật ký mẫu 14 ngày (tùy chọn)

└── Bao_Cao_Du_An_ScreenTime_Streamlit.pdf                       # Tài liệu giới thiệu và hướng dẫn sử dụng dự án
