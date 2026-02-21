# AIO Nexar Auto Pricer

Ứng dụng desktop hỗ trợ tự động tra cứu và điền giá linh kiện điện tử rẻ nhất từ **Nexar API** vào file Excel.

## Tính năng nổi bật
* **Giao diện trực quan**: Cung cấp giao diện đồ họa kéo thả dễ sử dụng.
* **Đa API Key (Chống Rate Limit)**: Nexar API có giới hạn số lượng request. Ứng dụng hỗ trợ cấu hình **nhiều API Key cùng lúc**. Khi một key bị hết hạn ngạch (Rate Limit), hệ thống sẽ tự động chuyển sang key tiếp theo để tiếp tục công việc mà không bị gián đoạn.
* **Xử lý nền**: Ứng dụng xử lý dữ liệu hàng loạt mà không gây đơ giao diện.
* **Tự động quy đổi ngoại tệ**: Tự động quy đổi giá USD, EUR sang VND để chọn ra mức giá nội địa tốt nhất.

## Hướng dẫn sử dụng

### 1. Chuẩn bị File Excel
File Excel nguồn `.xlsx` của bạn cần có tối thiểu 3 cột với tiêu đề sau ở bất kỳ vị trí nào:
- `Mã NSX`: Mã linh kiện (MPN) (VD: `CRCW060310K0FKEA`)
- `NSX`: Tên hãng sản xuất (VD: `Vishay`)
- `Số lượng`: Số lượng linh kiện cần mua (VD: `1000`)

### 2. Cài đặt API Key
1. Mở ứng dụng, chuyển sang tab **Cấu hình API Key**.
2. Nhấn **Thêm Key**.
3. Nhập `NEXAR_CLIENT_ID` và `NEXAR_CLIENT_SECRET` của bạn.
4. *Mẹo: Bạn nên thêm từ 2-3 bộ Key khác nhau để hệ thống tự động luân phiên (xoay vòng) khi một tài khoản bị Nexar giới hạn rate limit.*

### 3. Tra cứu giá
1. Chuyển sang tab **Xử lý File Excel**.
2. Bấm chọn file Excel mà bạn đã chuẩn bị.
3. Bấm **Xử lý và lưu file kết quả**.
4. Ứng dụng sẽ tạo ra một file mới có đuôi `_with_price.xlsx` nằm cùng thư mục với file gốc, chứa cột **Giá nhỏ nhất** và **Distributor** (kèm link mua hàng).

## Dành cho Lập trình viên
Xem chi tiết kiến trúc phần mềm và cách chỉnh sửa ở file [DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md).

### Build file `.exe`
Để đóng gói thành file `.exe` chạy trực tiếp không cần cài đặt Python:
```bash
pip install pyinstaller openpyxl requests
pyinstaller AIO_Nexar.spec
```
File thực thi cuối cùng sẽ nằm trong thư mục `dist/AIO_Nexar.exe`.