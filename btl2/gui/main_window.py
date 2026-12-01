"""
Main Window GUI cho phần mềm chuyển đổi PDF sang DOCX.
Giao diện hiện đại sử dụng CustomTkinter, hỗ trợ kéo thả tệp, xử lý đa luồng,
hiển thị tiến trình trực quan theo thời gian thực và chuẩn hóa hoàn toàn Tiếng Việt.
"""

import os
import sys
import re
import threading
import time
from datetime import datetime
from typing import List, Dict, Any, Optional

import customtkinter as ctk
from tkinter import filedialog, messagebox

# Hỗ trợ kéo & thả tệp qua TkinterDnD2 nếu có sẵn
HAS_DND = False
try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
    class TkRoot(ctk.CTk, TkinterDnD.DnDWrapper):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.TkdndVersion = TkinterDnD._require(self)
    HAS_DND = True
except Exception:
    class TkRoot(ctk.CTk):
        pass
    HAS_DND = False

from core.converter import PDFToDocxConverter, ConversionOptions, ConversionResult
from core.utils import parse_page_range, get_pdf_info, format_file_size


ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")


class MainWindow(TkRoot):
    def __init__(self):
        super().__init__()

        self.title("PDF sang DOCX Pro - Chuẩn Bố Cục & Tiếng Việt")
        self.geometry("980x740")
        self.minsize(880, 640)

        # Trạng thái ứng dụng
        self.file_queue: List[Dict[str, Any]] = []
        self.is_converting: bool = False
        self.cancel_requested: bool = False
        self.last_output_dir: Optional[str] = None
        self.current_theme: str = "System"

        # Khởi tạo giao diện
        self._build_header()
        self._build_drop_zone()
        self._build_queue_area()
        self._build_options_area()
        self._build_progress_and_console()
        self._build_footer()

        # Đăng ký sự kiện kéo thả nếu có DnD
        if HAS_DND:
            self.drop_target_register(DND_FILES)
            self.dnd_bind('<<Drop>>', self._on_dnd_drop)

    # ========================== GIAO DIỆN ==========================

    def _build_header(self):
        header_frame = ctk.CTkFrame(self, corner_radius=10, fg_color=("gray90", "gray17"))
        header_frame.pack(fill="x", padx=15, pady=(12, 6))

        # Tiêu đề bên trái
        title_box = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_box.pack(side="left", padx=15, pady=10)

        title_label = ctk.CTkLabel(
            title_box,
            text="📑 PDF sang Word DOCX Pro",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(anchor="w")

        subtitle_label = ctk.CTkLabel(
            title_box,
            text="Bảo toàn 100% bố cục, bảng biểu, ảnh và tương thích trọn vẹn Tiếng Việt có dấu",
            font=ctk.CTkFont(size=12),
            text_color=("gray40", "gray65")
        )
        subtitle_label.pack(anchor="w")

        # Nút đổi chế độ sáng/tối bên phải
        theme_box = ctk.CTkFrame(header_frame, fg_color="transparent")
        theme_box.pack(side="right", padx=15, pady=10)

        self.theme_btn = ctk.CTkSegmentedButton(
            theme_box,
            values=["Hệ thống", "Sáng", "Tối"],
            command=self._change_theme
        )
        self.theme_btn.set("Hệ thống")
        self.theme_btn.pack(side="right")

    def _build_drop_zone(self):
        # Khu vực thao tác thêm tệp
        action_bar = ctk.CTkFrame(self, fg_color="transparent")
        action_bar.pack(fill="x", padx=15, pady=4)

        btn_add_files = ctk.CTkButton(
            action_bar,
            text="➕ Thêm tệp PDF",
            width=140,
            command=self._choose_files,
            font=ctk.CTkFont(size=13, weight="bold")
        )
        btn_add_files.pack(side="left", padx=(0, 10))

        btn_add_folder = ctk.CTkButton(
            action_bar,
            text="📁 Thêm cả thư mục",
            width=150,
            command=self._choose_folder,
            font=ctk.CTkFont(size=13)
        )
        btn_add_folder.pack(side="left", padx=(0, 10))

        btn_clear = ctk.CTkButton(
            action_bar,
            text="🗑️ Xóa danh sách",
            width=120,
            fg_color=("gray75", "gray30"),
            hover_color=("gray65", "gray40"),
            command=self._clear_queue,
            font=ctk.CTkFont(size=13)
        )
        btn_clear.pack(side="left")

        # Gợi ý kéo thả
        drag_hint = "💡 Mẹo: Bạn có thể kéo thả trực tiếp tệp PDF hoặc thư mục từ máy tính vào đây" if HAS_DND else ""
        self.hint_label = ctk.CTkLabel(
            action_bar,
            text=drag_hint,
            text_color=("gray50", "gray60"),
            font=ctk.CTkFont(size=12, slant="italic")
        )
        self.hint_label.pack(side="right", padx=5)

    def _build_queue_area(self):
        # Danh sách hàng đợi các tệp cần xử lý
        queue_container = ctk.CTkFrame(self, corner_radius=10)
        queue_container.pack(fill="both", expand=True, padx=15, pady=6)

        # Header của danh sách
        header = ctk.CTkFrame(queue_container, height=32, fg_color=("gray85", "gray22"), corner_radius=6)
        header.pack(fill="x", padx=8, pady=(8, 4))

        lbl_name = ctk.CTkLabel(header, text="Tên tệp PDF", font=ctk.CTkFont(weight="bold", size=12), width=380, anchor="w")
        lbl_name.pack(side="left", padx=12)

        lbl_size = ctk.CTkLabel(header, text="Kích thước", font=ctk.CTkFont(weight="bold", size=12), width=100, anchor="center")
        lbl_size.pack(side="left", padx=5)

        lbl_pages = ctk.CTkLabel(header, text="Số trang", font=ctk.CTkFont(weight="bold", size=12), width=80, anchor="center")
        lbl_pages.pack(side="left", padx=5)

        lbl_status = ctk.CTkLabel(header, text="Trạng thái", font=ctk.CTkFont(weight="bold", size=12), width=200, anchor="w")
        lbl_status.pack(side="left", padx=10)

        # Khung cuộn chứa từng dòng tệp
        self.queue_scroll = ctk.CTkScrollableFrame(queue_container, corner_radius=6)
        self.queue_scroll.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # Placeholder khi danh sách trống
        self.empty_label = ctk.CTkLabel(
            self.queue_scroll,
            text="Chưa có tệp nào được chọn.\nNhấn 'Thêm tệp PDF' hoặc kéo thả file PDF vào đây.",
            text_color=("gray50", "gray55"),
            font=ctk.CTkFont(size=14)
        )
        self.empty_label.pack(pady=40)

    def _build_options_area(self):
        # Khung tùy chọn nâng cao
        options_frame = ctk.CTkFrame(self, corner_radius=10)
        options_frame.pack(fill="x", padx=15, pady=6)

        # Cột 1: Dải trang
        col1 = ctk.CTkFrame(options_frame, fg_color="transparent")
        col1.pack(side="left", fill="both", expand=True, padx=15, pady=10)

        lbl_pages = ctk.CTkLabel(col1, text="📄 Dải trang cần chuyển đổi:", font=ctk.CTkFont(weight="bold", size=13))
        lbl_pages.pack(anchor="w", pady=(0, 4))

        self.page_choice_var = ctk.StringVar(value="all")
        
        rb_all = ctk.CTkRadioButton(
            col1, text="Tất cả các trang",
            variable=self.page_choice_var, value="all",
            command=self._on_page_mode_change
        )
        rb_all.pack(anchor="w", pady=2)

        page_custom_box = ctk.CTkFrame(col1, fg_color="transparent")
        page_custom_box.pack(anchor="w", pady=2)

        rb_custom = ctk.CTkRadioButton(
            page_custom_box, text="Tùy chọn trang:",
            variable=self.page_choice_var, value="custom",
            command=self._on_page_mode_change
        )
        rb_custom.pack(side="left")

        self.entry_pages = ctk.CTkEntry(
            page_custom_box,
            placeholder_text="vd: 1-5, 8, 10",
            width=150,
            state="disabled"
        )
        self.entry_pages.pack(side="left", padx=8)

        # Cột 2: Thư mục lưu kết quả
        col2 = ctk.CTkFrame(options_frame, fg_color="transparent")
        col2.pack(side="left", fill="both", expand=True, padx=15, pady=10)

        lbl_dest = ctk.CTkLabel(col2, text="📁 Thư mục lưu kết quả:", font=ctk.CTkFont(weight="bold", size=13))
        lbl_dest.pack(anchor="w", pady=(0, 4))

        self.dest_choice_var = ctk.StringVar(value="same")
        rb_same = ctk.CTkRadioButton(
            col2, text="Lưu cùng thư mục với file PDF gốc",
            variable=self.dest_choice_var, value="same",
            command=self._on_dest_mode_change
        )
        rb_same.pack(anchor="w", pady=2)

        dest_custom_box = ctk.CTkFrame(col2, fg_color="transparent")
        dest_custom_box.pack(anchor="w", pady=2)

        rb_custom_dest = ctk.CTkRadioButton(
            dest_custom_box, text="Thư mục riêng:",
            variable=self.dest_choice_var, value="custom",
            command=self._on_dest_mode_change
        )
        rb_custom_dest.pack(side="left")

        self.entry_dest_dir = ctk.CTkEntry(
            dest_custom_box,
            placeholder_text="Chọn thư mục...",
            width=180,
            state="disabled"
        )
        self.entry_dest_dir.pack(side="left", padx=(8, 4))

        self.btn_browse_dest = ctk.CTkButton(
            dest_custom_box,
            text="Duyệt...",
            width=65,
            state="disabled",
            command=self._browse_custom_dest
        )
        self.btn_browse_dest.pack(side="left")

        # Cột 3: Tùy chọn chất lượng & bổ sung
        col3 = ctk.CTkFrame(options_frame, fg_color="transparent")
        col3.pack(side="right", fill="both", expand=True, padx=15, pady=10)

        lbl_settings = ctk.CTkLabel(col3, text="⚙️ Cài đặt tối ưu:", font=ctk.CTkFont(weight="bold", size=13))
        lbl_settings.pack(anchor="w", pady=(0, 4))

        self.cb_high_res = ctk.CTkCheckBox(
            col3, text="Ảnh sắc nét cao (300 DPI)",
            onvalue=True, offvalue=False
        )
        self.cb_high_res.select()
        self.cb_high_res.pack(anchor="w", pady=2)

        self.cb_auto_open = ctk.CTkCheckBox(
            col3, text="Tự động mở thư mục khi xong",
            onvalue=True, offvalue=False
        )
        self.cb_auto_open.select()
        self.cb_auto_open.pack(anchor="w", pady=2)

    def _build_progress_and_console(self):
        # Khu vực tiến trình & Nhật ký xử lý
        prog_frame = ctk.CTkFrame(self, fg_color="transparent")
        prog_frame.pack(fill="x", padx=15, pady=4)

        status_info = ctk.CTkFrame(prog_frame, fg_color="transparent")
        status_info.pack(fill="x")

        self.lbl_status = ctk.CTkLabel(
            status_info,
            text="Sẵn sàng thực hiện.",
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w"
        )
        self.lbl_status.pack(side="left")

        self.lbl_percent = ctk.CTkLabel(
            status_info,
            text="0%",
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="e"
        )
        self.lbl_percent.pack(side="right")

        self.progressbar = ctk.CTkProgressBar(prog_frame, height=12)
        self.progressbar.set(0)
        self.progressbar.pack(fill="x", pady=(4, 6))

        # Nhật ký xử lý dạng thu nhỏ
        self.console = ctk.CTkTextbox(prog_frame, height=80, font=ctk.CTkFont(family="Consolas", size=11))
        self.console.pack(fill="x")
        self.console.insert("end", "[Hệ thống] Ứng dụng đã sẵn sàng. Hỗ trợ tiếng Việt Unicode UTF-8 & phân tích bố cục PDF.\n")
        self.console.configure(state="disabled")

    def _build_footer(self):
        # Thanh hành động chính dưới cùng
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", padx=15, pady=(4, 12))

        self.lbl_summary = ctk.CTkLabel(
            footer,
            text="Tổng: 0 tệp",
            text_color=("gray40", "gray65"),
            font=ctk.CTkFont(size=12)
        )
        self.lbl_summary.pack(side="left")

        self.btn_open_folder = ctk.CTkButton(
            footer,
            text="📂 Mở thư mục kết quả",
            width=170,
            fg_color=("gray70", "gray28"),
            state="disabled",
            command=self._open_output_folder
        )
        self.btn_open_folder.pack(side="left", padx=15)

        self.btn_cancel = ctk.CTkButton(
            footer,
            text="⏹ Dừng lại",
            width=120,
            fg_color="#D32F2F",
            hover_color="#B71C1C",
            state="disabled",
            command=self._cancel_conversion
        )
        self.btn_cancel.pack(side="right", padx=(8, 0))

        self.btn_start = ctk.CTkButton(
            footer,
            text="🚀 BẮT ĐẦU CHUYỂN ĐỔI",
            width=200,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#1976D2",
            hover_color="#1565C0",
            command=self._start_conversion
        )
        self.btn_start.pack(side="right")

    # ========================== SỰ KIỆN & THAO TÁC ==========================

    def _change_theme(self, value: str):
        mapping = {"Hệ thống": "System", "Sáng": "Light", "Tối": "Dark"}
        mode = mapping.get(value, "System")
        ctk.set_appearance_mode(mode)

    def _on_page_mode_change(self):
        if self.page_choice_var.get() == "custom":
            self.entry_pages.configure(state="normal")
            self.entry_pages.focus()
        else:
            self.entry_pages.configure(state="disabled")

    def _on_dest_mode_change(self):
        if self.dest_choice_var.get() == "custom":
            self.entry_dest_dir.configure(state="normal")
            self.btn_browse_dest.configure(state="normal")
        else:
            self.entry_dest_dir.configure(state="disabled")
            self.btn_browse_dest.configure(state="disabled")

    def _browse_custom_dest(self):
        folder = filedialog.askdirectory(title="Chọn thư mục lưu file Word DOCX")
        if folder:
            self.entry_dest_dir.configure(state="normal")
            self.entry_dest_dir.delete(0, "end")
            self.entry_dest_dir.insert(0, os.path.normpath(folder))

    def _choose_files(self):
        files = filedialog.askopenfilenames(
            title="Chọn các tệp PDF cần chuyển đổi",
            filetypes=[("PDF Documents", "*.pdf"), ("Tất cả các tệp", "*.*")]
        )
        if files:
            self._add_files_to_queue(files)

    def _choose_folder(self):
        folder = filedialog.askdirectory(title="Chọn thư mục chứa tệp PDF")
        if folder:
            pdf_files = [
                os.path.join(folder, f)
                for f in os.listdir(folder)
                if f.lower().endswith(".pdf")
            ]
            if pdf_files:
                self._add_files_to_queue(pdf_files)
            else:
                messagebox.showinfo("Thông báo", "Không tìm thấy tệp PDF nào trong thư mục đã chọn.")

    def _on_dnd_drop(self, event):
        data = event.data
        if not data:
            return
            
        pattern = r'\{([^}]+)\}|(\S+)'
        raw_paths = [m.group(1) or m.group(2) for m in re.finditer(pattern, data)]
        
        pdf_list = []
        for p in raw_paths:
            p = os.path.normpath(p)
            if os.path.isdir(p):
                for f in os.listdir(p):
                    if f.lower().endswith(".pdf"):
                        pdf_list.append(os.path.join(p, f))
            elif os.path.isfile(p) and p.lower().endswith(".pdf"):
                pdf_list.append(p)
                
        if pdf_list:
            self._add_files_to_queue(pdf_list)

    def _add_files_to_queue(self, paths: List[str]):
        existing_paths = {item["path"] for item in self.file_queue}
        new_count = 0

        for path in paths:
            path = os.path.normpath(path)
            if path in existing_paths or not os.path.isfile(path):
                continue

            info = get_pdf_info(path)
            item = {
                "path": path,
                "name": os.path.basename(path),
                "size_str": info["file_size_formatted"],
                "pages": info["total_pages"],
                "is_scanned": info["is_scanned"],
                "status": "Sẵn sàng",
                "out_docx": "",
                "frame": None,
                "lbl_status": None,
                "lbl_pages": None,
            }
            self.file_queue.append(item)
            existing_paths.add(path)
            new_count += 1

        if new_count > 0:
            self._render_queue()
            self._log(f"Đã thêm {new_count} tệp PDF vào danh sách chờ.")

    def _render_queue(self):
        # Xóa các widget con trong khung cuộn
        for widget in self.queue_scroll.winfo_children():
            widget.destroy()

        if not self.file_queue:
            self.empty_label = ctk.CTkLabel(
                self.queue_scroll,
                text="Chưa có tệp nào được chọn.\nNhấn 'Thêm tệp PDF' hoặc kéo thả file PDF vào đây.",
                text_color=("gray50", "gray55"),
                font=ctk.CTkFont(size=14)
            )
            self.empty_label.pack(pady=40)
            self.lbl_summary.configure(text="Tổng: 0 tệp")
            return

        total_pages_sum = 0
        for idx, item in enumerate(self.file_queue):
            total_pages_sum += item["pages"]

            row = ctk.CTkFrame(self.queue_scroll, fg_color=("gray92", "gray20"), corner_radius=6)
            row.pack(fill="x", pady=2, padx=2)
            item["frame"] = row

            # Tên file
            lbl_name = ctk.CTkLabel(
                row,
                text=f"📄 {item['name']}",
                font=ctk.CTkFont(weight="bold", size=12),
                width=370,
                anchor="w"
            )
            lbl_name.pack(side="left", padx=8, pady=6)

            # Dung lượng
            lbl_size = ctk.CTkLabel(
                row,
                text=item["size_str"],
                width=90,
                font=ctk.CTkFont(size=12),
                anchor="center"
            )
            lbl_size.pack(side="left", padx=4)

            # Số trang
            pages_text = f"{item['pages']} trang"
            if item.get("is_scanned"):
                pages_text += " (Scan)"
            lbl_p = ctk.CTkLabel(
                row,
                text=pages_text,
                width=80,
                font=ctk.CTkFont(size=12),
                anchor="center"
            )
            lbl_p.pack(side="left", padx=4)
            item["lbl_pages"] = lbl_p

            # Trạng thái
            status_color = self._get_status_color(item["status"])
            lbl_st = ctk.CTkLabel(
                row,
                text=item["status"],
                text_color=status_color,
                font=ctk.CTkFont(weight="bold", size=12),
                width=180,
                anchor="w"
            )
            lbl_st.pack(side="left", padx=10)
            item["lbl_status"] = lbl_st

            # Nút xóa tệp khỏi hàng đợi
            btn_del = ctk.CTkButton(
                row,
                text="✕",
                width=28,
                height=24,
                fg_color="transparent",
                hover_color=("gray80", "gray35"),
                text_color=("gray30", "gray80"),
                command=lambda i=idx: self._remove_item(i)
            )
            btn_del.pack(side="right", padx=6)

        self.lbl_summary.configure(text=f"Tổng: {len(self.file_queue)} tệp ({total_pages_sum} trang)")

    def _get_status_color(self, status: str):
        if "Thành công" in status:
            return "#4CAF50"  # Xanh lá
        elif "Lỗi" in status or "Thất bại" in status:
            return "#F44336"  # Đỏ
        elif "Đang" in status:
            return "#2196F3"  # Xanh dương
        return ("gray40", "gray65")

    def _remove_item(self, idx: int):
        if self.is_converting:
            messagebox.showwarning("Cảnh báo", "Đang trong quá trình chuyển đổi, không thể xóa tệp.")
            return
        if 0 <= idx < len(self.file_queue):
            removed = self.file_queue.pop(idx)
            self._render_queue()
            self._log(f"Đã gỡ tệp: {removed['name']}")

    def _clear_queue(self):
        if self.is_converting:
            messagebox.showwarning("Cảnh báo", "Đang trong quá trình chuyển đổi, không thể xóa danh sách.")
            return
        self.file_queue.clear()
        self._render_queue()
        self.progressbar.set(0)
        self.lbl_percent.configure(text="0%")
        self.lbl_status.configure(text="Sẵn sàng thực hiện.")
        self.btn_open_folder.configure(state="disabled")
        self._log("Đã xóa sạch hàng đợi.")

    def _log(self, msg: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.console.configure(state="normal")
        self.console.insert("end", f"[{timestamp}] {msg}\n")
        self.console.see("end")
        self.console.configure(state="disabled")

    # ========================== QUÁ TRÌNH CHUYỂN ĐỔI ==========================

    def _start_conversion(self):
        if not self.file_queue:
            messagebox.showwarning("Thông báo", "Vui lòng thêm ít nhất một tệp PDF vào danh sách trước khi bắt đầu.")
            return

        if self.is_converting:
            return

        # Kiểm tra tùy chọn thư mục đầu ra
        custom_out_dir = None
        if self.dest_choice_var.get() == "custom":
            custom_out_dir = self.entry_dest_dir.get().strip()
            if not custom_out_dir:
                messagebox.showerror("Lỗi", "Vui lòng chỉ định thư mục lưu kết quả hoặc chọn 'Lưu cùng thư mục file gốc'.")
                return
            if not os.path.exists(custom_out_dir):
                try:
                    os.makedirs(custom_out_dir, exist_ok=True)
                except Exception as e:
                    messagebox.showerror("Lỗi", f"Không thể tạo thư mục lưu: {e}")
                    return

        # Kiểm tra tùy chọn dải trang
        raw_pages_str = None
        if self.page_choice_var.get() == "custom":
            raw_pages_str = self.entry_pages.get().strip()
            if not raw_pages_str:
                messagebox.showwarning("Cảnh báo", "Bạn đã chọn 'Tùy chọn trang' nhưng chưa nhập số trang. Ứng dụng sẽ chuyển đổi tất cả.")
                raw_pages_str = None

        self.is_converting = True
        self.cancel_requested = False

        self.btn_start.configure(state="disabled")
        self.btn_cancel.configure(state="normal")
        self.btn_open_folder.configure(state="disabled")

        dpi_ratio = 4.0 if self.cb_high_res.get() else 2.5
        auto_open = self.cb_auto_open.get()

        thread = threading.Thread(
            target=self._worker_loop,
            args=(custom_out_dir, raw_pages_str, dpi_ratio, auto_open),
            daemon=True
        )
        thread.start()

    def _cancel_conversion(self):
        if self.is_converting:
            self.cancel_requested = True
            self.btn_cancel.configure(state="disabled")
            self.lbl_status.configure(text="Đang dừng tiến trình...")
            self._log("⚠️ Người dùng yêu cầu dừng chuyển đổi...")

    def _worker_loop(self, custom_out_dir: Optional[str], raw_pages_str: Optional[str], dpi_ratio: float, auto_open: bool):
        total_files = len(self.file_queue)
        successful_conversions = 0
        overall_start = time.perf_counter()

        converter = PDFToDocxConverter()

        for idx, item in enumerate(self.file_queue):
            if self.cancel_requested:
                break

            pdf_path = item["path"]
            file_name = item["name"]
            total_pages = item["pages"]

            # Xác định dải trang nếu người dùng chọn tùy chỉnh
            pages_list = None
            if raw_pages_str:
                pages_list = parse_page_range(raw_pages_str, total_pages)

            # Xác định đường dẫn file DOCX đầu ra
            if custom_out_dir:
                base_name = os.path.splitext(file_name)[0]
                docx_path = os.path.join(custom_out_dir, f"{base_name}.docx")
                self.last_output_dir = custom_out_dir
            else:
                base_name = os.path.splitext(pdf_path)[0]
                docx_path = f"{base_name}.docx"
                self.last_output_dir = os.path.dirname(pdf_path)

            item["out_docx"] = docx_path

            # Cập nhật UI: Bắt đầu xử lý file này
            file_prefix = f"[{idx + 1}/{total_files}]"
            self.after(0, lambda n=file_name, p=file_prefix: self._update_file_status(item, "Đang xử lý...", "#2196F3"))
            self.after(0, lambda msg=f"{file_prefix} Đang chuẩn bị tệp {file_name}...": self.lbl_status.configure(text=msg))
            self._log(f"Bắt đầu chuyển đổi: {file_name}")

            options = ConversionOptions(
                pages=pages_list,
                image_dpi_ratio=dpi_ratio,
                parse_lattice_table=True,
                parse_stream_table=True,
                extract_stream_table=True
            )

            # Callback tiến độ của từng file
            def file_progress(pct: float, msg: str):
                overall_pct = (idx + pct) / total_files
                self.after(0, lambda: self._update_progress(overall_pct, f"{file_prefix} {msg}"))
                self.after(0, lambda: self._update_file_status(item, f"Đang chạy {pct*100:.0f}%", "#2196F3"))

            result = converter.convert(
                pdf_path=pdf_path,
                docx_path=docx_path,
                options=options,
                progress_callback=file_progress,
                cancel_check=lambda: self.cancel_requested
            )

            if result.success:
                successful_conversions += 1
                self.after(0, lambda: self._update_file_status(item, "Thành công ✓", "#4CAF50"))
                self._log(f"✓ Chuyển đổi thành công: {file_name} -> {os.path.basename(docx_path)} ({result.elapsed_time:.2f}s)")
            else:
                if self.cancel_requested:
                    self.after(0, lambda: self._update_file_status(item, "Đã hủy", "#FF9800"))
                    self._log(f"Tạm dừng tại: {file_name}")
                else:
                    self.after(0, lambda: self._update_file_status(item, "Thất bại ✗", "#F44336"))
                    self._log(f"✗ Lỗi khi chuyển đổi {file_name}: {result.error_message}")

        total_time = time.perf_counter() - overall_start

        # Kết thúc luồng
        self.after(0, lambda: self._on_worker_finished(successful_conversions, total_files, total_time, auto_open))

    def _update_file_status(self, item: Dict[str, Any], text: str, color: str):
        if item.get("lbl_status"):
            item["lbl_status"].configure(text=text, text_color=color)

    def _update_progress(self, percent: float, status_text: str):
        self.progressbar.set(percent)
        self.lbl_percent.configure(text=f"{percent * 100:.0f}%")
        self.lbl_status.configure(text=status_text)

    def _on_worker_finished(self, success_count: int, total_count: int, elapsed: float, auto_open: bool):
        self.is_converting = False
        self.btn_start.configure(state="normal")
        self.btn_cancel.configure(state="disabled")

        if self.cancel_requested:
            self.lbl_status.configure(text=f"Tiến trình đã được dừng bởi người dùng. Đã xong {success_count}/{total_count} tệp.")
            self.progressbar.set(0)
            self.lbl_percent.configure(text="0%")
            self._log("Đã dừng quá trình chuyển đổi.")
            messagebox.showinfo("Đã dừng", f"Đã dừng quá trình chuyển đổi.\nThành công: {success_count}/{total_count} tệp.")
        else:
            self.progressbar.set(1.0)
            self.lbl_percent.configure(text="100%")
            self.lbl_status.configure(text=f"Hoàn thành xuất sắc {success_count}/{total_count} tệp trong {elapsed:.2f} giây!")
            self._log(f"🎉 Hoàn thành toàn bộ tiến trình ({success_count}/{total_count} tệp trong {elapsed:.2f}s).")

            if self.last_output_dir and os.path.exists(self.last_output_dir):
                self.btn_open_folder.configure(state="normal")

            if auto_open and self.last_output_dir and os.path.exists(self.last_output_dir):
                try:
                    os.startfile(self.last_output_dir)
                except Exception:
                    pass

            messagebox.showinfo(
                "Hoàn thành",
                f"Đã hoàn thành chuyển đổi {success_count}/{total_count} tệp PDF sang DOCX!\nThời gian: {elapsed:.2f} giây."
            )

    def _open_output_folder(self):
        if self.last_output_dir and os.path.exists(self.last_output_dir):
            try:
                os.startfile(self.last_output_dir)
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể mở thư mục: {e}")
        else:
            messagebox.showinfo("Thông báo", "Chưa có thư mục kết quả nào khả dụng.")

