"""
Chương trình chính (Entry Point) khởi chạy ứng dụng GUI:
Chuyển đổi PDF sang Word DOCX chất lượng cao - Chuẩn tiếng Việt & Bố cục.
"""

import sys
import os
import warnings

warnings.filterwarnings("ignore", category=FutureWarning, module="fitz")

# Đảm bảo đường dẫn module luôn trỏ đúng thư mục dự án
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

# Thiết lập High DPI awareness trên Windows để giao diện hiển thị sắc nét
if sys.platform.startswith('win'):
    try:
        import ctypes
        # SetProcessDpiAwareness(2) = Per-monitor DPI aware
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

from gui.main_window import MainWindow


def main():
    try:
        app = MainWindow()
        app.mainloop()
    except KeyboardInterrupt:
        pass
    except Exception as e:
        import traceback
        traceback.print_exc()
        try:
            from tkinter import messagebox
            messagebox.showerror("Lỗi khởi chạy", f"Đã xảy ra lỗi khi chạy phần mềm:\n{e}")
        except Exception:
            pass


if __name__ == "__main__":
    main()
