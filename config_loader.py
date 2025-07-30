
import os

# Attempt to import python-dotenv.  If unavailable, provide a fallback
try:
    from dotenv import load_dotenv  # type: ignore
except ImportError:
    def load_dotenv(path: str = None) -> None:

        if not path or not os.path.exists(path):
            return
        try:
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#') or '=' not in line:
                        continue
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    if key and key not in os.environ:
                        os.environ[key] = value
        except Exception:
            # Intentionally ignore any errors when loading the file
            pass

def _get_inv_path() -> str:
    """Return the path to the .inv file next to this module."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), '.inv')

def load_credentials() -> tuple:

    inv_path = _get_inv_path()
    if os.path.exists(inv_path):
        load_dotenv(inv_path)
    else:
        # Fall back to default .env file if present
        load_dotenv()
    client_id = os.environ.get('NEXAR_CLIENT_ID')
    client_secret = os.environ.get('NEXAR_CLIENT_SECRET')
    return client_id, client_secret


def prompt_new_credentials() -> tuple:

    try:
        import tkinter as tk  # type: ignore
        from tkinter import simpledialog, messagebox  # type: ignore
    except ImportError:
        # Without Tkinter we cannot prompt interactively; return no credentials
        return None, None

    # Use a hidden root window for dialogs
    root = tk.Tk()
    root.withdraw()
    client_id = simpledialog.askstring('Nexar Key', 'Nhập NEXAR_CLIENT_ID mới:')
    client_secret = simpledialog.askstring('Nexar Secret', 'Nhập NEXAR_CLIENT_SECRET mới:')
    if client_id and client_secret:
        inv_path = _get_inv_path()
        try:
            with open(inv_path, 'w', encoding='utf-8') as f:
                f.write(f'NEXAR_CLIENT_ID={client_id}\n')
                f.write(f'NEXAR_CLIENT_SECRET={client_secret}\n')
        except Exception:
            messagebox.showwarning('Lỗi', 'Không thể ghi file cấu hình .inv mới.')
        # Update environment for current process
        os.environ['NEXAR_CLIENT_ID'] = client_id
        os.environ['NEXAR_CLIENT_SECRET'] = client_secret
        messagebox.showinfo('Cập nhật', 'API Key mới đã được lưu.')
        return client_id, client_secret
    else:
        messagebox.showwarning('Thiếu thông tin', 'Bạn phải nhập đầy đủ Client ID và Secret.')
        return None, None