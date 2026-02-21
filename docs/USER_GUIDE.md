# Hướng Dẫn Sử Dụng — AIO Nexar Auto Pricer

Công cụ tự động tra cứu và điền giá linh kiện điện tử rẻ nhất từ **Nexar API** vào file Excel.

---

## 📥 Tải Về & Khởi Động

1. Tải file [**AIO_Nexar.exe**](https://github.com/nicholas-atptit/bom-automatic-v2/raw/main/dist/AIO_Nexar.exe).
2. Lưu vào thư mục bất kỳ trên máy tính.
3. Double-click để mở — **không cần cài đặt Python hay bất cứ phần mềm nào**.

> ⚠️ **Windows Defender** có thể cảnh báo vì file `.exe` chưa có chữ ký số. Bấm **More info** → **Run anyway**.

---

## 🔑 Lấy API Key Từ Nexar

Ứng dụng cần ít nhất **1 cặp API Key** (Client ID + Client Secret) để hoạt động.

1. Truy cập [nexar.com/workspace](https://nexar.com/workspace/dashboard) → Đăng ký tài khoản miễn phí.
2. Tạo **Application** mới trong bảng điều khiển.
3. Sao chép **Client ID** và **Client Secret**.

> 💡 Nexar giới hạn số truy vấn miễn phí mỗi ngày. Tạo **2–3 tài khoản Nexar** với key riêng biệt nếu bạn cần xử lý file lớn (hàng trăm – hàng ngàn linh kiện).

---

## ⚙️ Thêm API Key Vào Ứng Dụng

1. Mở ứng dụng → Tab **⚙️ Cấu hình API Key**.
2. Bấm **➕ Thêm Key** → Nhập **Client ID** → OK → Nhập **Client Secret** → OK.
3. Key mới sẽ xuất hiện trong danh sách (Secret được ẩn bớt).
4. Lặp lại để thêm nhiều Key.

**Xóa Key:** Chọn Key trong danh sách → Bấm **❌ Xóa Key** → Xác nhận.

> Key được lưu trong file `keys.json` bên cạnh file `.exe`. Nếu bạn di chuyển `.exe`, hãy mang theo `keys.json`.

---

## 📋 Chuẩn Bị File Excel

File Excel nguồn (`.xlsx`) **bắt buộc** phải có 3 cột với tiêu đề:

| Tên cột | Ý nghĩa | Ví dụ |
|---|---|---|
| **NSX** | Tên nhà sản xuất | `Vishay`, `TI` |
| **Mã NSX** | Mã linh kiện (MPN) | `CRCW060310K0FKEA` |
| **Số lượng** | Số lượng cần mua | `1000` |

Các cột có thể nằm ở bất kỳ vị trí nào — phần mềm tự động quét 20 hàng đầu tiên để tìm.

---

## ▶️ Chạy Tra Cứu Giá

1. Tab **🏠 Xử lý File Excel** → Bấm **📁 Chọn file...**
2. Chọn file `.xlsx` đã chuẩn bị.
3. Bấm **▶ Xử lý và lưu file kết quả**.
4. Thanh tiến trình chạy — giao diện **không bị đơ**.
5. Hộp thoại **Thành công** hiện ra khi hoàn tất.

---

## 📊 Đọc Kết Quả

File kết quả được tạo **cùng thư mục** file gốc: `<tên_gốc>_with_price.xlsx`

| Cột mới | Nội dung |
|---|---|
| **Giá nhỏ nhất** | Giá rẻ nhất (VND) từ tất cả nhà phân phối |
| **Distributor** | Tên nhà phân phối (click = mở link mua hàng) |

---

## 💱 Tỷ Giá Real-Time

Ứng dụng tự động lấy tỷ giá **real-time** từ Internet cho **150+ loại tiền tệ** (USD, EUR, JPY, GBP, CNY...). Tỷ giá được cache 1 giờ và tự động làm mới.

Nếu không có Internet, ứng dụng dùng tỷ giá mặc định (1 USD = 27,000 VND).

---

## 🔄 Cơ Chế Tự Động Xoay Key

Khi đang xử lý:
1. Dùng **Key 1** để tra cứu.
2. Key 1 hết quota → **tự động chuyển Key 2** (không dừng, không báo lỗi).
3. Tất cả Key hết quota → hỏi nhập Key mới.

Toàn bộ diễn ra **tự động 100%** ở phía sau.

---

## ❓ FAQ

| Câu hỏi | Trả lời |
|---|---|
| **File `keys.json` ở đâu?** | Cùng thư mục với `AIO_Nexar.exe` |
| **Dùng được bao nhiêu Key?** | Không giới hạn |
| **Tỷ giá có chính xác không?** | Lấy real-time từ API. Fallback: 1 USD = 27,000 VND |
| **Cần Internet không?** | Cần khi tra giá. Nếu mất mạng giữa chừng, ứng dụng dùng tỷ giá cache |
