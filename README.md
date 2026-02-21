# AIO Nexar Auto Pricer

Ứng dụng desktop hỗ trợ tự động tra cứu và điền giá linh kiện điện tử rẻ nhất từ **Nexar API** vào file Excel.

## ⬇️ Tải về (Portable)

> **Không cần cài đặt Python!** Tải file `.exe` về, chạy trực tiếp trên Windows.

👉 [**Tải AIO_Nexar.exe tại đây**](https://github.com/nicholas-atptit/bom-automatic-v2/raw/main/dist/AIO_Nexar.exe)

## Tính năng nổi bật
* **Giao diện trực quan**: Giao diện đồ họa 2 tab dễ sử dụng, không cần dòng lệnh.
* **Đa API Key (Chống Rate Limit)**: Hỗ trợ cấu hình **nhiều API Key cùng lúc**. Khi một key bị hết hạn ngạch, hệ thống tự động chuyển sang key tiếp theo mà không gián đoạn.
* **Xử lý nền**: Xử lý dữ liệu hàng loạt trong luồng riêng, không gây đơ giao diện.
* **Tự động quy đổi ngoại tệ**: Quy đổi USD, EUR sang VND để chọn giá tốt nhất.

## Hướng dẫn nhanh

### 1. Cài đặt API Key
1. Mở ứng dụng → Tab **⚙️ Cấu hình API Key**.
2. Bấm **➕ Thêm Key** → Nhập `Client ID` và `Client Secret`.
3. *Mẹo: Thêm 2-3 key để tự động luân phiên khi bị rate limit.*

### 2. Tra cứu giá
1. Tab **🏠 Xử lý File Excel** → Bấm **📁 Chọn file...**.
2. Chọn file Excel (`.xlsx`) có các cột: `Mã NSX`, `NSX`, `Số lượng`.
3. Bấm **▶ Xử lý và lưu file kết quả**.
4. File kết quả `_with_price.xlsx` sẽ được tạo cùng thư mục.

## Cấu trúc dự án

```
bom-automatic-v2/
├── main.py                  # Entry point
├── AIO_Nexar.spec           # PyInstaller build config
├── dist/
│   └── AIO_Nexar.exe        # Portable executable
│
├── src/                     # Source code
│   ├── __init__.py
│   ├── main_gui.py          # Giao diện (GUI)
│   ├── processor.py         # Logic xử lý Excel + tra cứu giá
│   ├── nexar_client.py      # Nexar API client
│   └── config_loader.py     # Quản lý API keys
│
└── docs/                    # Documentation
    ├── USER_GUIDE.md         # Hướng dẫn sử dụng
    └── DEVELOPER_GUIDE.md    # Tài liệu kỹ thuật
```

## Tài liệu
- [Hướng dẫn sử dụng chi tiết](docs/USER_GUIDE.md)
- [Tài liệu dành cho lập trình viên](docs/DEVELOPER_GUIDE.md)

## License
MIT License — xem file [LICENSE](LICENSE).