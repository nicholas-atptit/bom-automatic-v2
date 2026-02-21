"""Configuration loader module.

Manages Nexar API credentials stored in keys.json.
Supports loading, saving, adding, and removing multiple API key pairs.
Includes legacy migration from the old .inv file format.
"""

import os
import json


def _get_base_dir() -> str:
    """Return the project root directory (one level up from src/)."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_keys_path() -> str:
    """Return the path to keys.json in the project root."""
    return os.path.join(_get_base_dir(), "keys.json")


def _get_inv_path() -> str:
    """Return the path to the legacy .inv file in the project root."""
    return os.path.join(_get_base_dir(), ".inv")


def _migrate_inv_to_json() -> None:
    """Migrate the legacy .inv file to the new keys.json format (one-time)."""
    inv_path = _get_inv_path()
    keys_path = get_keys_path()

    if not os.path.exists(inv_path):
        return
    if os.path.exists(keys_path):
        return

    client_id = None
    client_secret = None
    try:
        with open(inv_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()
                if key == "NEXAR_CLIENT_ID":
                    client_id = value
                elif key == "NEXAR_CLIENT_SECRET":
                    client_secret = value
    except Exception:
        pass

    if client_id and client_secret:
        keys_data = [{"client_id": client_id, "client_secret": client_secret}]
        try:
            with open(keys_path, "w", encoding="utf-8") as f:
                json.dump(keys_data, f, indent=4)
            try:
                os.rename(inv_path, inv_path + ".backup")
            except Exception:
                pass
        except Exception:
            pass


def load_credentials() -> list[tuple[str, str]]:
    """Return a list of (client_id, client_secret) from keys.json."""
    _migrate_inv_to_json()
    keys_path = get_keys_path()
    credentials: list[tuple[str, str]] = []

    if os.path.exists(keys_path):
        try:
            with open(keys_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    for item in data:
                        cid = item.get("client_id")
                        csec = item.get("client_secret")
                        if cid and csec:
                            credentials.append((cid, csec))
        except Exception:
            pass

    # Fallback: check environment variables
    if not credentials:
        env_id = os.environ.get("NEXAR_CLIENT_ID")
        env_secret = os.environ.get("NEXAR_CLIENT_SECRET")
        if env_id and env_secret:
            credentials.append((env_id, env_secret))

    return credentials


def save_credentials(credentials: list[tuple[str, str]]) -> bool:
    """Save the list of credentials to keys.json. Returns True on success."""
    keys_path = get_keys_path()
    data = [{"client_id": cid, "client_secret": csec} for cid, csec in credentials]
    try:
        with open(keys_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
        return True
    except Exception as e:
        print(f"Error saving keys: {e}")
        return False


def add_credential(client_id: str, client_secret: str) -> bool:
    """Append a new credential pair. Prevents exact duplicates."""
    creds = load_credentials()
    if (client_id, client_secret) not in creds:
        creds.append((client_id, client_secret))
    return save_credentials(creds)


def remove_credential(client_id: str) -> bool:
    """Remove a credential by its client_id. Returns True if removed."""
    creds = load_credentials()
    new_creds = [(cid, csec) for cid, csec in creds if cid != client_id]
    if len(creds) != len(new_creds):
        return save_credentials(new_creds)
    return False


def prompt_new_credentials() -> tuple[str, str] | tuple[None, None]:
    """Fallback UI prompt to ask the user for a new API key pair."""
    try:
        import tkinter as tk
        from tkinter import simpledialog, messagebox
    except ImportError:
        return None, None

    # Use existing root if available, otherwise create a hidden one
    try:
        root = tk._default_root or tk.Tk()
        if not tk._default_root:
            root.withdraw()
    except Exception:
        root = tk.Tk()
        root.withdraw()

    client_id = simpledialog.askstring("Nexar Key", "Nhập NEXAR_CLIENT_ID mới:", parent=root)
    client_secret = simpledialog.askstring("Nexar Secret", "Nhập NEXAR_CLIENT_SECRET mới:", parent=root)
    if client_id and client_secret:
        if add_credential(client_id, client_secret):
            messagebox.showinfo("Cập nhật", "API Key mới đã được lưu.", parent=root)
            return client_id, client_secret
        else:
            messagebox.showwarning("Lỗi", "Không thể ghi file cấu hình mới.", parent=root)
            return None, None
    else:
        messagebox.showwarning("Thiếu thông tin", "Bạn phải nhập đầy đủ Client ID và Secret.", parent=root)
        return None, None
