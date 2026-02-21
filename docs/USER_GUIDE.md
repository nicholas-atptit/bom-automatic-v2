# Hướng Dẫn Sử Dụng: AIO Nexar Auto Pricer

Chào mừng bạn đến với **AIO Nexar Auto Pricer**! Công cụ tự động tìm kiếm và điền giá linh kiện điện tử rẻ nhất từ **Nexar API** vào file Excel báo giá.

---

## 📥 Bước 1: Tải và Khởi Động

1. Tải file **AIO_Nexar.exe** từ [trang GitHub](https://github.com/nicholas-atptit/bom-automatic-v2/raw/main/dist/AIO_Nexar.exe).
2. Lưu file vào bất kỳ thư mục nào trên máy tính.
3. Double-click để mở — **không cần cài đặt** bất cứ thứ gì.

> ⚠️ Windows Defender có thể cảnh báo vì đây là file `.exe` chưa có chữ ký số. Bấm **More info** → **Run anyway** để tiếp tục.

---

## 🔑 Bước 2: Lấy API Key từ Nexar

Để ứng dụng hoạt động, bạn cần ít nhất 1 cặp API Key từ Nexar:

1. Truy cập [Nexar Workspace](https://nexar.com/workspace/dashboard) và đăng ký tài khoản miễn phí.
2. Tạo một **Application** mới trong bảng điều khiển.
3. Sao chép **Client ID** và **Client Secret** — đây là 2 giá trị bạn cần nhập vào phần mềm.

> 💡 **Mẹo quan trọng:** Nexar giới hạn số lượng truy vấn mỗi ngày cho mỗi tài khoản. Nếu bạn cần xử lý file Excel lớn (hàng trăm đến hàng ngàn linh kiện), hãy tạo **2-3 tài khoản Nexar** khác nhau để có nhiều cặp Key.

---

## ⚙️ Bước 3: Thêm API Key vào Ứng Dụng

1. Mở ứng dụng.
2. Chuyển sang tab **⚙️ Cấu hình API Key**.
3. Bấm **➕ Thêm Key**.
4. Nhập **Client ID** → Bấm OK.
5. Nhập **Client Secret** → Bấm OK.
6. Key mới sẽ xuất hiện trong danh sách (Secret được ẩn bớt để an toàn).

Lặp lại để thêm nhiều Key hơn. Ứng dụng sẽ tự động lưu vào file `keys.json` cạnh file `.exe`.

### Xóa Key
- Chọn Key trong danh sách → Bấm **❌ Xóa Key** → Xác nhận.

---

## 📋 Bước 4: Chuẩn Bị File Excel

File Excel nguồn (`.xlsx`) của bạn **bắt buộc** phải có 3 cột với tiêu đề chính xác sau:

| Tên cột | Ý nghĩa | Ví dụ |
|---|---|---|
| `NSX` | Tên nhà sản xuất | `Vishay`, `Texas Instruments` |
| `Mã NSX` | Mã linh kiện (MPN) | `CRCW060310K0FKEA` |
| `Số lượng` | Số lượng cần mua | `1000` |

> Các cột này có thể nằm ở bất kỳ vị trí nào trong bảng — phần mềm sẽ tự động tìm kiếm trong 20 hàng đầu tiên.

---

## ▶️ Bước 5: Chạy Tra Cứu Giá

1. Chuyển sang tab **🏠 Xử lý File Excel**.
2. Bấm **📁 Chọn file...** → Trỏ đến file Excel đã chuẩn bị.
3. Bấm **▶ Xử lý và lưu file kết quả**.
4. Thanh tiến trình sẽ chạy — giao diện **không bị đơ** trong lúc xử lý.
5. Khi hoàn tất, hộp thoại **Thành Công** sẽ hiện ra.

---

## 📊 Bước 6: Đọc Kết Quả

File kết quả được tạo **cùng thư mục** với file gốc, có tên `<tên_file_gốc>_with_price.xlsx`.

Ví dụ: `BOM_Linh_Kien.xlsx` → `BOM_Linh_Kien_with_price.xlsx`

File kết quả sẽ có thêm 2 cột mới:

| Cột mới | Nội dung |
|---|---|
| **Giá nhỏ nhất** | Giá rẻ nhất (VND) tìm thấy trên toàn bộ nhà phân phối |
| **Distributor** | Tên nhà phân phối có giá rẻ nhất (click để mở link mua hàng) |

---

## 🔄 Cơ Chế Tự Động Xoay Key (Rate Limit)

Khi đang xử lý file Excel:
- Ứng dụng dùng **Key đầu tiên** trong danh sách để tra cứu.
- Nếu Nexar từ chối do hết quota → Ứng dụng **tự động chuyển sang Key tiếp theo** mà không dừng lại.
- Nếu **tất cả Key** đều hết quota → Ứng dụng sẽ hỏi bạn nhập Key mới ngay lập tức.
- Toàn bộ quá trình này diễn ra **tự động 100%** ở phía sau.

---

## ❓ Câu Hỏi Thường Gặp

**Q: File `keys.json` nằm ở đâu?**
A: Cùng thư mục với file `AIO_Nexar.exe`. Nếu bạn di chuyển file `.exe`, hãy mang theo `keys.json`.

**Q: Tôi có thể dùng bao nhiêu Key?**
A: Không giới hạn. Thêm càng nhiều Key, xử lý càng nhiều linh kiện trong một lần chạy.

**Q: Giá hiển thị có chính xác không?**
A: Giá được lấy real-time từ Nexar API. Tỷ giá quy đổi mặc định: 1 USD = 27,000 VND, 1 EUR = 30,000 VND.

---

*Chúc bạn tiết kiệm hàng giờ tra cứu giá linh kiện! 🚀*
