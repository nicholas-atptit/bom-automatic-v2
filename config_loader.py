import os
import json

def get_keys_path() -> str:
    """Return the path to the keys.json file next to this module."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), 'keys.json')

def _get_inv_path() -> str:
    """Return the path to the legacy .inv file."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), '.inv')

def _migrate_inv_to_json() -> None:
    """Migrate the legacy .inv file to the new keys.json format."""
    inv_path = _get_inv_path()
    keys_path = get_keys_path()

    if not os.path.exists(inv_path):
        return
    
    # Do not overwrite if keys.json already exists
    if os.path.exists(keys_path):
        return

    # Basic parse for .inv
    client_id = None
    client_secret = None
    try:
        with open(inv_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#') or '=' not in line:
                    continue
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip()
                if key == 'NEXAR_CLIENT_ID':
                    client_id = value
                elif key == 'NEXAR_CLIENT_SECRET':
                    client_secret = value
    except Exception:
        pass

    if client_id and client_secret:
        keys_data = [{"client_id": client_id, "client_secret": client_secret}]
        try:
            with open(keys_path, 'w', encoding='utf-8') as f:
                json.dump(keys_data, f, indent=4)
            # Rename the old file so it doesn't get migrated again
            try:
                os.rename(inv_path, inv_path + '.backup')
            except Exception:
                pass
        except Exception:
            pass

def load_credentials() -> list[tuple[str, str]]:
    """Return a list of (client_id, client_secret) from keys.json."""
    _migrate_inv_to_json()
    keys_path = get_keys_path()

    credentials = []

    # First check keys.json
    if os.path.exists(keys_path):
        try:
            with open(keys_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    for item in data:
                        cid = item.get('client_id')
                        csec = item.get('client_secret')
                        if cid and csec:
                            credentials.append((cid, csec))
        except Exception:
            pass

    # If empty, check environment variables as a last resort
    if not credentials:
        env_id = os.environ.get('NEXAR_CLIENT_ID')
        env_secret = os.environ.get('NEXAR_CLIENT_SECRET')
        if env_id and env_secret:
            credentials.append((env_id, env_secret))

    return credentials

def save_credentials(credentials: list[tuple[str, str]]) -> bool:
    """Save the list of credentials to keys.json. Returns True if successful."""
    keys_path = get_keys_path()
    data = [{"client_id": cid, "client_secret": csec} for cid, csec in credentials]
    try:
        with open(keys_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)
        return True
    except Exception as e:
        print(f"Error saving keys: {e}")
        return False

def add_credential(client_id: str, client_secret: str) -> bool:
    """Append a new credential to keys.json."""
    creds = load_credentials()
    # Prevent exact duplicates
    if (client_id, client_secret) not in creds:
        creds.append((client_id, client_secret))
    return save_credentials(creds)

def remove_credential(client_id: str) -> bool:
    """Remove a credential from keys.json by client_id."""
    creds = load_credentials()
    new_creds = [(cid, csec) for cid, csec in creds if cid != client_id]
    if len(creds) != len(new_creds):
        return save_credentials(new_creds)
    return False

def prompt_new_credentials() -> tuple[str, str] | tuple[None, None]:
    """Legacy UI prompt - will be replaced mostly by the Settings UI, but kept as a fallback."""
    try:
        import tkinter as tk  # type: ignore
        from tkinter import simpledialog, messagebox  # type: ignore
    except ImportError:
        return None, None

    # Use a hidden root window for dialogs
    root = tk.Tk()
    root.withdraw()
    client_id = simpledialog.askstring('Nexar Key', 'Nhập NEXAR_CLIENT_ID mới:')
    client_secret = simpledialog.askstring('Nexar Secret', 'Nhập NEXAR_CLIENT_SECRET mới:')
    if client_id and client_secret:
        if add_credential(client_id, client_secret):
            messagebox.showinfo('Cập nhật', 'API Key mới đã được lưu.')
            return client_id, client_secret
        else:
            messagebox.showwarning('Lỗi', 'Không thể ghi file cấu hình mới.')
            return None, None
    else:
        messagebox.showwarning('Thiếu thông tin', 'Bạn phải nhập đầy đủ Client ID và Secret.')
        return None, None