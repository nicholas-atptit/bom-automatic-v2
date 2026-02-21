# AIO Nexar Auto Pricer

Ứng dụng desktop hỗ trợ tự động tra cứu và điền giá linh kiện điện tử rẻ nhất từ **Nexar API** vào file Excel.

## ⬇️ Tải về (Portable)

> **Không cần cài đặt Python!** Tải file `.exe` về, chạy trực tiếp trên Windows.

👉 [**Tải AIO_Nexar.exe tại đây**](https://github.com/nicholas-atptit/bom-automatic-v2/raw/main/dist/AIO_Nexar.exe)

## Tính năng nổi bật
* **Giao diện trực quan**: Cung cấp giao diện đồ họa kéo thả dễ sử dụng.
* **Đa API Key (Chống Rate Limit)**: Nexar API có giới hạn số lượng request. Ứng dụng hỗ trợ cấu hình **nhiều API Key cùng lúc**. Khi một key bị hết hạn ngạch (Rate Limit), hệ thống sẽ tự động chuyển sang key tiếp theo để tiếp tục công việc mà không bị gián đoạn.
* **Xử lý nền**: Ứng dụng xử lý dữ liệu hàng loạt mà không gây đơ giao diện.
* **Tự động quy đổi ngoại tệ**: Tự động quy đổi giá USD, EUR sang VND để chọn ra mức giá nội địa tốt nhất.

## Cấu trúc dự án

```
bom-automatic-v2/
├── main.py                  # Entry point - chạy file này để khởi động
├── AIO_Nexar.spec           # PyInstaller build config
├── keys.json                # (auto-generated) API keys storage
├── README.md
├── LICENSE                  # MIT License
│
├── src/                     # Source code
│   ├── __init__.py
│   ├── main_gui.py          # Giao diện Tkinter (GUI)
│   ├── processor.py         # Logic xử lý Excel + tra cứu giá
│   ├── nexar_client.py      # Nexar API client (OAuth2, GraphQL)
│   └── config_loader.py     # Quản lý API keys (keys.json)
│
└── docs/                    # Documentation
    ├── USER_GUIDE.md         # Hướng dẫn sử dụng cho người dùng
    └── DEVELOPER_GUIDE.md    # Tài liệu kỹ thuật cho lập trình viên
```

## Hướng dẫn nhanh

### 1. Chạy ứng dụng
```bash
pip install openpyxl requests
python main.py
```

### 2. Cài đặt API Key
1. Mở ứng dụng, chuyển sang tab **Cấu hình API Key**.
2. Nhấn **Thêm Key** và nhập `NEXAR_CLIENT_ID` + `NEXAR_CLIENT_SECRET`.
3. *Mẹo: Thêm 2-3 key để tự động luân phiên khi bị rate limit.*

### 3. Tra cứu giá
1. Chuyển sang tab **Xử lý File Excel**.
2. Chọn file Excel (`.xlsx`) có các cột: `Mã NSX`, `NSX`, `Số lượng`.
3. Bấm **Xử lý và lưu file kết quả**.
4. File kết quả `_with_price.xlsx` sẽ được tạo cùng thư mục.

### Build file `.exe`
```bash
pip install pyinstaller
pyinstaller AIO_Nexar.spec
```

## Tài liệu
- [Hướng dẫn sử dụng](docs/USER_GUIDE.md)
- [Tài liệu kỹ thuật](docs/DEVELOPER_GUIDE.md)

## License
MIT License - xem file [LICENSE](LICENSE).