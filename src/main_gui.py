"""Main GUI module.

Provides the Tkinter-based desktop interface for selecting Excel files,
managing API keys, and triggering the price lookup process.
"""

import os
import threading

try:
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox, simpledialog
except ImportError:
    raise ImportError("Tkinter is not available. The GUI cannot be started.")

from src.processor import process_file
from src import config_loader


class PriceApp:
    """Tkinter application for processing Excel BOM files with Nexar pricing."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("AIO: Điền giá nhỏ nhất (VND) tự động từ Nexar")
        self.root.geometry("650x450")
        self.root.minsize(600, 400)

        # Theme & Style
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        style.configure("TFrame", background="#f0f0f0")
        style.configure("TLabel", background="#f0f0f0", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 12, "bold"))
        style.configure("TButton", font=("Segoe UI", 10), padding=6)
        style.configure("Action.TButton", font=("Segoe UI", 10, "bold"), foreground="#005aa3")

        self.input_path: str = ""
        self.output_path: str = ""

        # Notebook (Tabs)
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.frame_main = ttk.Frame(self.notebook, padding=20)
        self.notebook.add(self.frame_main, text="🏠 Xử lý File Excel")

        self.frame_settings = ttk.Frame(self.notebook, padding=20)
        self.notebook.add(self.frame_settings, text="⚙️ Cấu hình API Key")

        self._setup_main_tab()
        self._setup_settings_tab()

    # ------------------------------------------------------------------
    # Tab 1: Excel Processing
    # ------------------------------------------------------------------
    def _setup_main_tab(self):
        ttk.Label(
            self.frame_main,
            text="Chọn file Excel (.xlsx) nguồn để tra cứu giá Nexar:",
            style="Header.TLabel",
        ).pack(anchor="w", pady=(0, 10))

        frame_file = ttk.Frame(self.frame_main)
        frame_file.pack(fill="x", pady=10)

        self.btn_browse = ttk.Button(frame_file, text="📁 Chọn file...", command=self.browse)
        self.btn_browse.pack(side="left", padx=(0, 10))

        self.lbl_file = ttk.Label(frame_file, text="Chưa chọn file nào", foreground="gray")
        self.lbl_file.pack(side="left", fill="x", expand=True)

        self.btn_run = ttk.Button(
            self.frame_main,
            text="▶ Xử lý và lưu file kết quả",
            style="Action.TButton",
            command=self.run_thread,
            state=tk.DISABLED,
        )
        self.btn_run.pack(pady=20, fill="x")

        self.lbl_status = ttk.Label(
            self.frame_main, text="", foreground="green", font=("Segoe UI", 10, "italic")
        )
        self.lbl_status.pack(pady=5)

        self.progress = ttk.Progressbar(self.frame_main, mode="indeterminate")

    # ------------------------------------------------------------------
    # Tab 2: API Key Settings
    # ------------------------------------------------------------------
    def _setup_settings_tab(self):
        ttk.Label(
            self.frame_settings,
            text="Quản lý Danh sách Nexar API Keys:",
            style="Header.TLabel",
        ).pack(anchor="w", pady=(0, 10))

        frame_list = ttk.Frame(self.frame_settings)
        frame_list.pack(fill="both", expand=True, pady=10)

        scrollbar = ttk.Scrollbar(frame_list)
        scrollbar.pack(side="right", fill="y")

        self.key_listbox = tk.Listbox(
            frame_list, yscrollcommand=scrollbar.set, font=("Consolas", 10), selectmode=tk.SINGLE
        )
        self.key_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.key_listbox.yview)

        frame_btns = ttk.Frame(self.frame_settings)
        frame_btns.pack(fill="x", pady=10)

        ttk.Button(frame_btns, text="➕ Thêm Key", command=self.add_key).pack(side="left", padx=(0, 10))
        ttk.Button(frame_btns, text="❌ Xóa Key", command=self.remove_key).pack(side="left")

        self.refresh_key_list()

    # ------------------------------------------------------------------
    # Key Management
    # ------------------------------------------------------------------
    def refresh_key_list(self):
        self.key_listbox.delete(0, tk.END)
        creds = config_loader.load_credentials()
        for i, (cid, csec) in enumerate(creds):
            masked = csec[:4] + "*" * 10 if len(csec) > 4 else "***"
            self.key_listbox.insert(tk.END, f"{i + 1}. CID: {cid} | SEC: {masked}")
        if not creds:
            self.key_listbox.insert(tk.END, "(Chưa có API Key nào được cấu hình)")

    def add_key(self):
        client_id = simpledialog.askstring("Nexar Key", "Nhập NEXAR_CLIENT_ID mới:", parent=self.root)
        if not client_id:
            return
        client_secret = simpledialog.askstring("Nexar Secret", "Nhập NEXAR_CLIENT_SECRET mới:", parent=self.root)
        if not client_secret:
            return
        if config_loader.add_credential(client_id.strip(), client_secret.strip()):
            messagebox.showinfo("Thành công", "Đã thêm API Key mới.", parent=self.root)
            self.refresh_key_list()
        else:
            messagebox.showerror("Lỗi", "Không thể lưu API Key.", parent=self.root)

    def remove_key(self):
        selection = self.key_listbox.curselection()
        if not selection:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn một API Key để xóa.", parent=self.root)
            return
        idx = selection[0]
        creds = config_loader.load_credentials()
        if idx >= len(creds):
            return
        cid = creds[idx][0]
        if messagebox.askyesno("Xác nhận", f"Bạn có chắc muốn xóa Key: {cid}?", parent=self.root):
            if config_loader.remove_credential(cid):
                self.refresh_key_list()
            else:
                messagebox.showerror("Lỗi", "Không thể xóa API Key.", parent=self.root)

    # ------------------------------------------------------------------
    # File Selection & Processing
    # ------------------------------------------------------------------
    def browse(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx")])
        if path:
            self.input_path = path
            self.lbl_file.config(text=path, foreground="black")
            self.btn_run.config(state=tk.NORMAL)
            self.lbl_status.config(text="")

    def run_thread(self) -> None:
        if not self.input_path:
            messagebox.showwarning("Chưa chọn file", "Vui lòng chọn file Excel đầu vào.")
            return
        creds = config_loader.load_credentials()
        if not creds:
            messagebox.showwarning(
                "Thiếu API Key",
                'Chưa có API Key. Vui lòng thêm Key trong tab "Cấu hình API Key".',
            )
            self.notebook.select(self.frame_settings)
            return

        self.btn_run.config(state=tk.DISABLED)
        self.btn_browse.config(state=tk.DISABLED)
        self.progress.pack(fill="x", pady=5)
        self.progress.start(10)
        self.lbl_status.config(text="Đang xử lý dữ liệu... Vui lòng đợi.", foreground="blue")
        threading.Thread(target=self._run_process, daemon=True).start()

    def _run_process(self) -> None:
        dir_name = os.path.dirname(self.input_path)
        file_name = os.path.splitext(os.path.basename(self.input_path))[0] + "_with_price.xlsx"
        self.output_path = os.path.join(dir_name, file_name)
        try:
            ok, msg = process_file(self.input_path, self.output_path)
        except Exception as e:
            ok, msg = False, f"Lỗi không xác định: {e}"
        self.root.after(0, self._process_done, ok, msg)

    def _process_done(self, ok: bool, msg: str):
        self.progress.stop()
        self.progress.pack_forget()
        self.btn_run.config(state=tk.NORMAL)
        self.btn_browse.config(state=tk.NORMAL)
        if ok:
            self.lbl_status.config(text=msg, foreground="green")
            messagebox.showinfo("Thành công", msg)
        else:
            self.lbl_status.config(text=msg, foreground="red")
            messagebox.showerror("Lỗi", msg)
