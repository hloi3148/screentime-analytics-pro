"""
Dashboard phân tích thời gian sử dụng điện thoại - Bản nâng cao (ScreenTime Analytics Pro).
Cách chạy trên Terminal:
    pip install streamlit pandas plotly numpy
    streamlit run app_pro.py
"""

# Nạp 4 thư viện cốt lõi: tính toán mảng (numpy), xử lý bảng (pandas), vẽ biểu đồ (plotly) và dựng web (streamlit)
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


### ---------- 1. Cấu hình trang & Tiêu đề ----------
# Thiết lập thông tin tab trình duyệt và mở rộng giao diện toàn màn hình (layout="wide") để hiển thị nhiều biểu đồ cạnh nhau
st.set_page_config(
    page_title="ScreenTime Analytics Pro",
    page_icon="📱",
    layout="wide",
)
st.title("📱 Nhật Ký & Phân Tích Thời Gian Màn Hình")
st.caption("Dự án cá nhân theo dõi thói quen sử dụng thiết bị số và tối ưu hóa sự tập trung.")


### ---------- 2. Hàm tải hoặc tạo dữ liệu mẫu ----------
# @st.cache_data: Lưu tạm bảng dữ liệu vào RAM. Khi người dùng bấm đổi bộ lọc, web không phải đọc lại file CSV từ đầu -> chạy mượt hơn
@st.cache_data
def tai_du_lieu(uploaded_file) -> pd.DataFrame:
    # Ưu tiên 1: Đọc file CSV do người dùng tải lên từ thanh công cụ bên trái (encoding="utf-8-sig" để không lỗi font tiếng Việt)
    if uploaded_file is not None:
        return pd.read_csv(uploaded_file, encoding="utf-8-sig")

    # Ưu tiên 2: Nếu chưa tải file lên, thử tìm file dữ liệu mẫu có sẵn trong thư mục dự án
    try:
        return pd.read_csv("du_lieu_mau_dien_thoai.csv", encoding="utf-8-sig")
    except FileNotFoundError:
        # Ưu tiên 3 (Dự phòng): Tự sinh dữ liệu giả lập 14 ngày gần nhất để web luôn chạy được ngay cả khi chưa có file CSV
        np.random.seed(42)  # Cố định hạt giống ngẫu nhiên để mỗi lần chạy đều ra cùng một bộ số liệu kiểm thử
        ngay_list = pd.date_range(end=pd.Timestamp.today().normalize(), periods=14)
        apps = [
            ("TikTok", "Giải trí"),
            ("YouTube", "Giải trí"),
            ("Facebook", "Mạng xã hội"),
            ("Messenger", "Mạng xã hội"),
            ("VS Code / Termux", "Học tập & Công việc"),
            ("Notion", "Học tập & Công việc"),
            ("Chrome", "Tiện ích"),
            ("Shopee", "Mua sắm"),
        ]

        # Trọng số tần suất dùng điện thoại theo 24 khung giờ (0h -> 23h), cao điểm vào buổi trưa và tối
        # Cần chia cho tổng (ty_trong_gio.sum()) để chuẩn hóa tổng xác suất đúng bằng 1.0, tránh lỗi ValueError của NumPy
        ty_trong_gio = np.array([
            0.02, 0.01, 0.005, 0.005, 0.005, 0.01,  # 0h - 5h: Rạng sáng (rất ít dùng)
            0.03, 0.05, 0.06, 0.06, 0.05, 0.06,     # 6h - 11h: Buổi sáng
            0.08, 0.06, 0.05, 0.05, 0.05, 0.06,     # 12h - 17h: Nghỉ trưa & buổi chiều
            0.07, 0.07, 0.08, 0.08, 0.05, 0.03      # 18h - 23h: Buổi tối (cao điểm)
        ])
        xac_suat_gio = ty_trong_gio / ty_trong_gio.sum()

        rows = []
        for n in ngay_list:
            # Mỗi ngày sinh ngẫu nhiên từ 15 đến 29 phiên mở ứng dụng, mỗi phiên kéo dài 5 - 44 phút
            for _ in range(np.random.randint(15, 30)):
                app, nhom = apps[np.random.randint(len(apps))]
                gio = np.random.choice(range(24), p=xac_suat_gio)
                phut = np.random.randint(5, 45)
                rows.append([n.strftime("%Y-%m-%d"), gio, app, nhom, phut])

        return pd.DataFrame(rows, columns=["Ngày", "Khung giờ", "Tên ứng dụng", "Danh mục", "Thời gian sử dụng (phút)"])


# Tạo nút tải file CSV ở thanh bên trái và nạp dữ liệu gốc
file_tai_len = st.sidebar.file_uploader("📂 Tải file CSV của bạn lên", type="csv")
df_goc = tai_du_lieu(file_tai_len)


### ---------- 3. Kiểm tra & Chuẩn hóa dữ liệu ----------
# Ánh xạ tên cột tiếng Việt sang tên biến ngắn gọn không dấu để dễ lập trình
TEN_COT = {
    "Ngày": "ngay",
    "Khung giờ": "gio",
    "Tên ứng dụng": "app",
    "Danh mục": "nhom",
    "Thời gian sử dụng (phút)": "phut",
}

# Kiểm tra tính hợp lệ: Nếu file tải lên thiếu bất kỳ cột bắt buộc nào thì báo lỗi đỏ và dừng chương trình an toàn
cot_thieu = [c for c in TEN_COT if c not in df_goc.columns]
if cot_thieu:
    st.error(f"File thiếu cột: {', '.join(cot_thieu)}. Vui lòng kiểm tra lại định dạng.")
    st.stop()

df = df_goc.rename(columns=TEN_COT).copy()

# Làm giàu dữ liệu thời gian: Chuyển sang kiểu ngày chuẩn, suy ra Thứ trong tuần (0 = Thứ 2 -> 6 = Chủ Nhật)
df["ngay"] = pd.to_datetime(df["ngay"])
df["thu_so"] = df["ngay"].dt.dayofweek
MAP_THU = {0: "Thứ 2", 1: "Thứ 3", 2: "Thứ 4", 3: "Thứ 5", 4: "Thứ 6", 5: "Thứ 7", 6: "Chủ Nhật"}
df["thu_ten"] = df["thu_so"].map(MAP_THU)

# Phân loại tự động: Thứ 7 (5) và Chủ Nhật (6) là "Cuối tuần", các ngày còn lại là "Ngày thường"
df["loai_ngay"] = np.where(df["thu_so"] >= 5, "Cuối tuần", "Ngày thường")


### ---------- 4. Thanh công cụ lọc bên trái (Sidebar) ----------
st.sidebar.header("⚙️ Bộ lọc & Mục tiêu")

# Bộ lọc 1: Chọn khoảng ngày cần xem
min_date, max_date = df["ngay"].min().date(), df["ngay"].max().date()
khoang_ngay = st.sidebar.date_input(
    "Chọn khoảng thời gian",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)
if isinstance(khoang_ngay, tuple) and len(khoang_ngay) == 2:
    df = df[(df["ngay"].dt.date >= khoang_ngay[0]) & (df["ngay"].dt.date <= khoang_ngay[1])]

# Bộ lọc 2: So sánh hành vi giữa Ngày thường và Cuối tuần
chon_loai_ngay = st.sidebar.radio("Loại ngày", ["Tất cả", "Ngày thường", "Cuối tuần"], horizontal=True)
if chon_loai_ngay != "Tất cả":
    df = df[df["loai_ngay"] == chon_loai_ngay]

# Bộ lọc 3 & 4: Chọn nhóm ứng dụng muốn theo dõi và kéo thanh trượt đặt ngưỡng mục tiêu (giờ/ngày)
tat_ca_nhom = sorted(df["nhom"].unique())
nhom_chon = st.sidebar.multiselect("Nhóm ứng dụng", tat_ca_nhom, default=tat_ca_nhom)
muc_tieu_gio = st.sidebar.slider("🎯 Mục tiêu giới hạn (giờ/ngày)", min_value=1.0, max_value=12.0, value=4.0, step=0.5)

# Lọc dữ liệu theo nhóm đã chọn; nếu không còn dòng dữ liệu nào thì hiện cảnh báo vàng và tạm dừng vẽ biểu đồ
df = df[df["nhom"].isin(nhom_chon)]
if not nhom_chon or df.empty:
    st.warning("Không có dữ liệu phù hợp với bộ lọc hiện tại. Hãy điều chỉnh lại bộ lọc.")
    st.stop()


### ---------- 5. Tính toán chỉ số KPI & Cảnh báo ----------
# Tính các chỉ số tổng hợp sau khi đã áp dụng toàn bộ bộ lọc ở Sidebar
so_ngay = df["ngay"].nunique()
tong_phut = df["phut"].sum()
tb_gio_ngay = (tong_phut / so_ngay) / 60
chenh_lech_muc_tieu = tb_gio_ngay - muc_tieu_gio

# Đếm số ngày có tổng giờ vượt quá ngưỡng mục tiêu và tìm ứng dụng chiếm nhiều thời gian nhất
tong_theo_ngay = df.groupby("ngay")["phut"].sum() / 60
so_ngay_vuot = (tong_theo_ngay > muc_tieu_gio).sum()
app_top = df.groupby("app")["phut"].sum().idxmax()
phut_app_top = df.groupby("app")["phut"].sum().max()

# Lọc riêng khung giờ thức khuya (từ 23h đêm đến 4h sáng hôm sau) để tính tỷ lệ sử dụng ban đêm
phut_dem = df[df["gio"].isin([23, 0, 1, 2, 3, 4])]["phut"].sum()
ty_le_dem = (phut_dem / tong_phut * 100) if tong_phut > 0 else 0

# Chia màn hình thành 4 cột bằng nhau để hiển thị 4 thẻ chỉ số KPI
c1, c2, c3, c4 = st.columns(4)
c1.metric("Tổng thời gian", f"{tong_phut / 60:.1f} giờ", f"Trong {so_ngay} ngày")
c2.metric(
    "Trung bình / ngày",
    f"{tb_gio_ngay:.1f} giờ",
    f"{chenh_lech_muc_tieu:+.1f} giờ so với mục tiêu",
    # delta_color="inverse": Đảo màu cảnh báo -> Vượt mục tiêu (+) tô màu ĐỎ (xấu), thấp hơn mục tiêu (-) tô màu XANH (tốt)
    delta_color="inverse",
)
c3.metric("Số ngày vượt ngưỡng", f"{so_ngay_vuot} / {so_ngay} ngày", f"Ngưỡng: {muc_tieu_gio}h")
c4.metric("Ứng dụng dùng nhiều nhất", app_top, f"{phut_app_top / 60:.1f} giờ")

# Tự động bật cảnh báo nếu thời gian dùng điện thoại ban đêm vượt quá 15% tổng thời gian
if ty_le_dem > 15:
    st.warning(
        f"⚠️ Cảnh báo thức khuya: Bạn dành **{ty_le_dem:.1f}%** ({phut_dem / 60:.1f} giờ) "
        f"thời gian dùng điện thoại trong khung giờ 23h - 4h sáng."
    )

st.divider()


### ---------- 6. Giao diện 3 Tabs phân tích chuyên sâu ----------
tab1, tab2, tab3 = st.tabs(["📊 Tổng quan & Xu hướng", "🕒 Thói quen & Giờ giấc", "📋 Dữ liệu chi tiết"])

with tab1:
    # Chia Tab 1 thành 2 cột theo tỷ lệ chiều rộng 2 : 1 (cột trái rộng gấp đôi cột phải)
    col_trai, col_phai = st.columns([2, 1])

    with col_trai:
        st.subheader("Xu hướng sử dụng từng ngày so với mục tiêu")
        # Gom tổng phút theo từng ngày và danh mục, sau đó quy đổi sang giờ để vẽ biểu đồ cột chồng
        theo_ngay = df.groupby(["ngay", "nhom"], as_index=False)["phut"].sum()
        theo_ngay["gio_su_dung"] = theo_ngay["phut"] / 60
        fig_ngay = px.bar(
            theo_ngay,
            x="ngay",
            y="gio_su_dung",
            color="nhom",
            labels={"ngay": "Ngày", "gio_su_dung": "Số giờ", "nhom": "Danh mục"},
        )
        # Vẽ đường kẻ ngang nét đứt màu đỏ tại mức mục tiêu để dễ nhận biết các ngày dùng lố giờ
        fig_ngay.add_hline(y=muc_tieu_gio, line_dash="dash", line_color="red", annotation_text="Mục tiêu")
        st.plotly_chart(fig_ngay, use_container_width=True)

    with col_phai:
        st.subheader("Tỷ trọng theo danh mục")
        # Vẽ biểu đồ tròn đục lỗ ở giữa (Donut chart, hole=0.45) thể hiện tỷ lệ phần trăm từng nhóm ứng dụng
        theo_nhom = df.groupby("nhom", as_index=False)["phut"].sum()
        fig_tron = px.pie(theo_nhom, values="phut", names="nhom", hole=0.45)
        fig_tron.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(fig_tron, use_container_width=True)

    st.subheader("Top 10 ứng dụng chiếm nhiều thời gian nhất (Giờ)")
    # Xếp hạng Top 10 ứng dụng dùng nhiều nhất và vẽ biểu đồ cột ngang (orientation="h")
    top_app = df.groupby(["app", "nhom"], as_index=False)["phut"].sum().sort_values("phut", ascending=False).head(10)
    top_app["gio_su_dung"] = top_app["phut"] / 60
    fig_app = px.bar(
        top_app,
        x="gio_su_dung",
        y="app",
        color="nhom",
        orientation="h",
        labels={"gio_su_dung": "Tổng số giờ", "app": "Ứng dụng", "nhom": "Danh mục"},
    )
    # Đảo trục Y để ứng dụng có số giờ cao nhất luôn nằm ở hàng trên cùng
    fig_app.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig_app, use_container_width=True)

with tab2:
    st.subheader("Bản đồ nhiệt: Mật độ sử dụng theo Thứ & Khung giờ")
    # Xoay bảng dữ liệu (pivot_table) thành ma trận 7 hàng (Thứ 2 -> CN) x 24 cột (0h -> 23h) để vẽ bản đồ nhiệt
    heatmap_data = df.pivot_table(index="thu_so", columns="gio", values="phut", aggfunc="mean", fill_value=0)
    heatmap_data = heatmap_data.reindex(index=range(7), columns=range(24), fill_value=0)
    heatmap_data.index = [MAP_THU[i] for i in heatmap_data.index]

    # Thang màu YlOrRd (Vàng -> Cam -> Đỏ): Ô càng đỏ đậm nghĩa là khung giờ đó dùng điện thoại càng nhiều
    fig_heat = px.imshow(
        heatmap_data,
        labels=dict(x="Khung giờ trong ngày (0h - 23h)", y="Thứ trong tuần", color="Phút TB"),
        color_continuous_scale="YlOrRd",
        aspect="auto",
    )
    st.plotly_chart(fig_heat, use_container_width=True)

    st.subheader("Phân bổ thời gian trung bình theo khung giờ (Phút/ngày)")
    # Tính số phút trung bình mỗi ngày theo từng khung giờ và vẽ biểu đồ miền xếp chồng
    theo_gio = df.pivot_table(index="gio", columns="nhom", values="phut", aggfunc="sum", fill_value=0)
    theo_gio = theo_gio.reindex(range(24), fill_value=0) / so_ngay
    st.area_chart(theo_gio)

with tab3:
    st.subheader("Tra cứu & Tải xuống dữ liệu đã lọc")
    # Ô tìm kiếm nhanh theo tên ứng dụng (case=False: không phân biệt chữ hoa hay chữ thường)
    tim_app = st.text_input("🔍 Tìm kiếm nhanh theo tên ứng dụng:", placeholder="Ví dụ: YouTube, TikTok...")
    df_hien_thi = df[df["app"].str.contains(tim_app, case=False, na=False)] if tim_app else df

    # Hiển thị bảng dữ liệu chi tiết, sắp xếp ngày mới nhất lên đầu
    st.dataframe(
        df_hien_thi[["ngay", "thu_ten", "gio", "app", "nhom", "phut"]].sort_values(["ngay", "gio"], ascending=[False, True]),
        use_container_width=True,
        hide_index=True,
    )

    # Nút xuất bảng dữ liệu đang xem ra file CSV chuẩn UTF-8-SIG để mở bằng Excel không bị lỗi tiếng Việt
    csv_xuat = df_hien_thi.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="⬇️ Tải xuống dữ liệu hiện tại (.CSV)",
        data=csv_xuat,
        file_name="bao_cao_man_hinh_da_loc.csv",
        mime="text/csv",
    )