"""
Core converter module: Chuyển đổi PDF sang DOCX chất lượng cao.
Giữ nguyên 100% bố cục: văn bản, căn lề, bảng biểu, hình ảnh, đường nét và hỗ trợ tiếng Việt.
"""

import os
import sys
import time
import logging
import warnings
from dataclasses import dataclass, field
from typing import List, Optional, Callable, Dict, Any

# Bỏ qua cảnh báo deprecation nội bộ của thư viện fitz/pymupdf
warnings.filterwarnings("ignore", category=FutureWarning, module="fitz")

from pdf2docx.converter import Converter
from docx import Document
import fitz

# Tắt các log info mặc định của thư viện con để giữ giao diện console & GUI sạch sẽ
logging.getLogger().setLevel(logging.ERROR)
for name in ('pdf2docx', 'fitz', 'docx'):
    logging.getLogger(name).setLevel(logging.ERROR)


@dataclass
class ConversionOptions:
    """Tùy chọn cấu hình chuyển đổi để đạt độ chính xác cao nhất."""
    pages: Optional[List[int]] = None           # Danh sách các trang cần chuyển (0-indexed)
    image_dpi_ratio: float = 4.0                # Độ nét hình ảnh (4.0 ~ 288 DPI, 3.0 ~ 216 DPI)
    parse_lattice_table: bool = True            # Nhận diện bảng có đường viền (kẻ ô)
    parse_stream_table: bool = True             # Nhận diện bảng không viền (dựa vào khoảng cách cột)
    extract_stream_table: bool = True           # Chuyển đổi bảng không viền thành bảng Word
    multi_processing: bool = False              # Chế độ xử lý đa luồng (cho file rất nhiều trang)
    cpu_count: int = 0                          # Số lượng CPU core khi chạy đa luồng (0 = tự động)
    password: Optional[str] = None              # Mật khẩu nếu file PDF bị khóa
    ignore_page_error: bool = True              # Bỏ qua lỗi nhỏ trên 1 trang để không gián đoạn cả file


@dataclass
class ConversionResult:
    """Kết quả sau khi thực hiện chuyển đổi."""
    success: bool
    pdf_path: str
    docx_path: str
    total_pages: int = 0
    converted_pages: int = 0
    elapsed_time: float = 0.0
    error_message: Optional[str] = None


class PDFToDocxConverter:
    """
    Bộ máy chuyển đổi PDF sang DOCX chuẩn hóa cho tài liệu tiếng Việt
    và giữ nguyên layout bằng công nghệ phân tích thị giác & vector của pdf2docx.
    """

    def __init__(self):
        pass

    def convert(
        self,
        pdf_path: str,
        docx_path: Optional[str] = None,
        options: Optional[ConversionOptions] = None,
        progress_callback: Optional[Callable[[float, str], None]] = None,
        cancel_check: Optional[Callable[[], bool]] = None
    ) -> ConversionResult:
        """
        Thực hiện chuyển đổi từ PDF sang DOCX với theo dõi tiến trình và hỗ trợ hủy bỏ.

        :param pdf_path: Đường dẫn tới file PDF đầu vào.
        :param docx_path: Đường dẫn lưu file DOCX đầu ra (nếu None sẽ tự đổi đuôi .docx).
        :param options: Các tùy chọn cấu hình.
        :param progress_callback: Hàm callback nhận (tiến độ từ 0.0 đến 1.0, thông báo trạng thái).
        :param cancel_check: Hàm kiểm tra người dùng có bấm hủy không (trả về True nếu muốn hủy).
        :return: Đối tượng ConversionResult.
        """
        start_time = time.perf_counter()
        
        if options is None:
            options = ConversionOptions()

        if not os.path.exists(pdf_path):
            return ConversionResult(
                success=False,
                pdf_path=pdf_path,
                docx_path=docx_path or "",
                error_message=f"Không tìm thấy tệp đầu vào: {pdf_path}"
            )

        if not docx_path:
            base, _ = os.path.splitext(pdf_path)
            docx_path = f"{base}.docx"

        # Đảm bảo thư mục lưu tồn tại
        out_dir = os.path.dirname(os.path.abspath(docx_path))
        if out_dir and not os.path.exists(out_dir):
            os.makedirs(out_dir, exist_ok=True)

        def report(progress: float, msg: str):
            if progress_callback:
                progress_callback(max(0.0, min(1.0, progress)), msg)

        def is_cancelled() -> bool:
            if cancel_check and cancel_check():
                return True
            return False

        report(0.02, "Đang khởi tạo bộ chuyển đổi...")
        if is_cancelled():
            return ConversionResult(False, pdf_path, docx_path, error_message="Đã hủy bởi người dùng.")

        cv = None
        try:
            # Khởi tạo Converter từ pdf2docx
            cv = Converter(pdf_file=pdf_path, password=options.password)
            
            # Cấu hình các tham số phân tích bố cục
            settings = cv.default_settings
            settings.update({
                'debug': False,
                'ocr': 0,
                'ignore_page_error': options.ignore_page_error,
                'clip_image_res_ratio': options.image_dpi_ratio,
                'parse_lattice_table': options.parse_lattice_table,
                'parse_stream_table': options.parse_stream_table,
                'extract_stream_table': options.extract_stream_table,
                'list_not_table': True,
                'multi_processing': options.multi_processing,
                'cpu_count': options.cpu_count,
            })

            # Bước 1: Nạp các trang tài liệu
            report(0.08, "Đang tải trang tài liệu...")
            if is_cancelled():
                return ConversionResult(False, pdf_path, docx_path, error_message="Đã hủy bởi người dùng.")

            cv.load_pages(pages=options.pages)
            target_pages = [p for p in cv._pages if not p.skip_parsing]
            num_pages = len(target_pages)

            if num_pages == 0:
                return ConversionResult(
                    False, pdf_path, docx_path,
                    error_message="Không có trang nào được chọn để chuyển đổi."
                )

            # Bước 2: Phân tích cấu trúc toàn tài liệu (lề trang, tiêu đề, footer)
            report(0.15, "Đang phân tích cấu trúc tổng thể (lề, header, footer)...")
            if is_cancelled():
                return ConversionResult(False, pdf_path, docx_path, error_message="Đã hủy bởi người dùng.")

            cv.parse_document(**settings)

            # Bước 3: Phân tích từng trang (đoạn văn, font chữ, bảng, ảnh, vector)
            # Tiến độ từ 0.20 đến 0.65
            for i, page in enumerate(target_pages, start=1):
                if is_cancelled():
                    return ConversionResult(False, pdf_path, docx_path, error_message="Đã hủy bởi người dùng.")

                pct = 0.20 + (i / num_pages) * 0.45
                report(pct, f"Đang bóc tách trang {i}/{num_pages}: Nhận diện bảng biểu, khối chữ và hình ảnh...")
                
                try:
                    page.parse(**settings)
                except Exception as e:
                    if not options.ignore_page_error:
                        raise e

            # Bước 4: Tạo tài liệu Word (.docx) từ các trang đã phân tích
            # Tiến độ từ 0.65 đến 0.95
            report(0.66, "Bắt đầu khởi tạo tài liệu Word (.docx)...")
            docx_file = Document()

            parsed_pages = [p for p in cv._pages if p.finalized]
            if not parsed_pages:
                return ConversionResult(
                    False, pdf_path, docx_path,
                    error_message="Không có trang nào được phân tích thành công."
                )

            num_parsed = len(parsed_pages)
            for i, page in enumerate(parsed_pages, start=1):
                if is_cancelled():
                    return ConversionResult(False, pdf_path, docx_path, error_message="Đã hủy bởi người dùng.")

                pct = 0.66 + (i / num_parsed) * 0.28
                report(pct, f"Đang tái tạo trang Word {i}/{num_parsed}: Định dạng kiểu chữ, căn lề và bảng...")
                
                try:
                    page.make_docx(docx_file)
                except Exception as e:
                    if not options.ignore_page_error:
                        raise e

            # Bước 5: Lưu tệp DOCX ra đĩa
            report(0.96, "Đang lưu tệp DOCX hoàn chỉnh...")
            if is_cancelled():
                return ConversionResult(False, pdf_path, docx_path, error_message="Đã hủy bởi người dùng.")

            # Nếu tệp đã tồn tại, xóa trước khi ghi đè
            if os.path.exists(docx_path):
                try:
                    os.remove(docx_path)
                except Exception:
                    pass

            docx_file.save(docx_path)

            elapsed = time.perf_counter() - start_time
            report(1.0, f"Chuyển đổi thành công trong {elapsed:.2f} giây!")

            return ConversionResult(
                success=True,
                pdf_path=pdf_path,
                docx_path=docx_path,
                total_pages=len(cv.fitz_doc) if cv.fitz_doc else num_pages,
                converted_pages=num_parsed,
                elapsed_time=elapsed
            )

        except Exception as e:
            elapsed = time.perf_counter() - start_time
            # Xóa tệp dở dang nếu có lỗi
            if os.path.exists(docx_path):
                try:
                    os.remove(docx_path)
                except Exception:
                    pass
            return ConversionResult(
                success=False,
                pdf_path=pdf_path,
                docx_path=docx_path,
                elapsed_time=elapsed,
                error_message=str(e)
            )
        finally:
            if cv:
                try:
                    cv.close()
                except Exception:
                    pass
