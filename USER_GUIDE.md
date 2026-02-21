# Hướng dẫn sử dụng: AIO Nexar (Bản Đa API Key)

Chào mừng bạn đến với **AIO Nexar Auto Pricer**! Đây là công cụ đắc lực giúp bạn tự động tìm kiếm và điền giá linh kiện điện tử rẻ nhất từ cơ sở dữ liệu khổng lồ của **Nexar API** thẳng vào file Excel báo giá của bạn.

Tài liệu này sẽ hướng dẫn bạn cách tải, cài đặt, và sử dụng hiệu quả công cụ này, đặc biệt là cách xử lý vấn đề **vượt giới hạn truy vấn (Rate Limit)** của Nexar.

---

## 1. Chuẩn bị File Excel Nguồn

Phần mềm sẽ đọc file báo giá `.xlsx` hiện tại của bạn. Để phần mềm hiểu được dữ liệu, file Excel của bạn bắt buộc phải có **3 cột** mang tên tiêu đề sau (có thể nằm ở bất kỳ đâu trên hàng đầu tiên):

- **`NSX`**: Viết tắt của Nhà Sản Xuất (Ví dụ: `Vishay`, `Texas Instruments`).
- **`Mã NSX`**: Mã part linh kiện của nhà sản xuất (MPN) (Ví dụ: `CRCW060310K0FKEA`).
- **`Số lượng`**: Số lượng linh kiện bạn cần mua (Hệ thống sẽ dựa vào số lượng này để chọn ra nhà phân phối có giá bán sỉ/lẻ rẻ nhất ứng với số lượng đặt hàng).

---

## 2. Giải Quyết Vấn Đề Rate Limit (Giới Hạn API)

### Tại sao lại bị giới hạn?
Tài khoản Nexar API miễn phí giới hạn số lượng tìm kiếm linh kiện mỗi ngày hoặc mỗi phút. Nếu bạn nạp một file Excel quá lớn (Vd: hàng ngàn mã linh kiện), Nexar sẽ chặn phần mềm lại nửa chừng, gây gián đoạn công việc.

### Giải pháp "Đa API Key" của ứng dụng
Để khắc phục hoàn toàn vấn đề này, phiên bản mới nhất của ứng dụng cho phép bạn **lưu cùng lúc nhiều tài khoản (API Keys) khác nhau**. 
Trong quá trình xử lý:
1. Máy tính sẽ dùng **Key 1** để tra cứu giá.
2. Nếu **Key 1** bị Nexar báo hết lượt (Rate Limited), ứng dụng sẽ tự động chuyển sang **Key 2** để làm tiếp **tự động** 100% ở phía sau (background) mà màn hình không hề bị đơ hay báo lỗi văng ứng dụng ra!

---

## 3. Cách Thiết Lập Nhiều API Keys

1. Khởi động phần mềm.
2. Bấm vào Tab **⚙️ Cấu hình API Key**.
3. Bạn sẽ thấy danh sách các Key hiện tại (hoặc trống nếu lần đầu sử dụng).
4. Bấm **➕ Thêm Key**.
5. Nhập **Client ID** và **Client Secret** (Lấy từ bảng điều khiển Nexar Workspace của bạn).
6. Lặp lại bước 4 và 5 để nạp **2 đến 3 API keys khác nhau** nếu bạn có lượng dữ liệu tìm kiếm siêu lớn.

*Lưu ý: Bạn có thể chọn và xóa bất cứ Key nào nếu tài khoản đó bị khóa hoặc không còn dùng được nữa.*

---

## 4. Chạy Tự Động Điền Giá

1. Chuyển sang Tab **🏠 Xử lý File Excel**.
2. Bấm nút **📁 Chọn file...** và trỏ đến file báo giá Excel (VD: `BOM_Linh_Kien.xlsx`).
3. Bấm nút **▶ Xử lý và lưu file kết quả**.
4. 🍵 Hãy đi uống một tách trà! Quá trình này sẽ chạy đa luồng phía sau, không làm máy tính bạn bị đơ giật. Thanh tiến trình (Progress bar) màu xanh sẽ chạy liên tục để báo hiệu máy đang làm việc.
5. Khi hoàn tất, một thông báo **Thành Công** sẽ hiện ra.

### File Kết Quả Nghĩ Gì?
Tại thư mục gốc chứa file Excel bạn vừa trỏ vào, phần mềm sẽ đẻ ra một file mới có đuôi `_with_price.xlsx` (Ví dụ `BOM_Linh_Kien_with_price.xlsx`).

Khi mở file này lên:
- Sẽ có thêm **1 cột Giá nhỏ nhất (VND)** đại diện cho giá rẻ nhất quy đổi ra tiền Việt Nam Đồng.
- Sẽ có thêm **1 cột Distributor** hiển thị tên đại lý có giá rẻ nhất (Ví dụ: Mouser, DigiKey). Click thẳng vào tên Distributor để mở trình duyệt bay tới link đặt mua linh kiện đó!

---
*Chúc bạn tiết kiệm hàng giờ liền ngồi tra cứu giá linh kiện!*
