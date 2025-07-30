
import os

try:
    import tkinter as tk  # type: ignore
    from tkinter import filedialog, messagebox  # type: ignore
except ImportError:
    # In environments without Tkinter support, raise an error so the user
    # understands why the GUI cannot be launched.
    raise ImportError('Tkinter is not available. The GUI cannot be started.')

from processor import process_file


class PriceApp:
    """A simple Tkinter application for selecting and processing Excel files."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title('AIO: Điền giá nhỏ nhất (VND) tự động từ Nexar')
        self.input_path: str = ''
        self.output_path: str = ''

        self.lbl = tk.Label(root, text='Chọn file Excel (.xlsx) nguồn:')
        self.lbl.pack(pady=5)
        self.btn_browse = tk.Button(root, text='Chọn file...', command=self.browse)
        self.btn_browse.pack(pady=5)
        self.lbl_file = tk.Label(root, text='', fg='blue')
        self.lbl_file.pack(pady=5)
        self.btn_run = tk.Button(root, text='Xử lý và lưu file kết quả', command=self.run, state=tk.DISABLED)
        self.btn_run.pack(pady=10)
        self.lbl_status = tk.Label(root, text='', fg='green')
        self.lbl_status.pack(pady=5)

    def browse(self) -> None:
        path = filedialog.askopenfilename(filetypes=[('Excel files', '*.xlsx')])
        if path:
            self.input_path = path
            self.lbl_file.config(text=path)
            self.btn_run.config(state=tk.NORMAL)
            self.lbl_status.config(text='')

    def run(self) -> None:
        if not self.input_path:
            messagebox.showwarning('Chưa chọn file', 'Vui lòng chọn file Excel đầu vào.')
            return
        dir_name = os.path.dirname(self.input_path)
        file_name = os.path.splitext(os.path.basename(self.input_path))[0] + '_with_price.xlsx'
        self.output_path = os.path.join(dir_name, file_name)
        ok, msg = process_file(self.input_path, self.output_path)
        if ok:
            self.lbl_status.config(text=msg, fg='green')
            messagebox.showinfo('Thành công', msg)
        else:
            self.lbl_status.config(text=msg, fg='red')
            messagebox.showerror('Lỗi', msg)


if __name__ == '__main__':
    root = tk.Tk()
    app = PriceApp(root)
    root.mainloop()