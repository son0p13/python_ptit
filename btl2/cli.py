"""
Command-Line Interface (CLI) cho phần mềm chuyển đổi PDF sang DOCX.
Hỗ trợ chuyển đổi từng file hoặc cả thư mục với đầy đủ tùy chọn chất lượng và dải trang.
"""

import os
import sys
import argparse
import time
import warnings

warnings.filterwarnings("ignore", category=FutureWarning, module="fitz")

# Đảm bảo mã hóa UTF-8 cho Windows Terminal / PowerShell
if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

from core.converter import PDFToDocxConverter, ConversionOptions
from core.utils import parse_page_range, get_pdf_info, format_file_size


def print_banner():
    banner = r"""
╔══════════════════════════════════════════════════════════════════════╗
║              PDF TO DOCX PRO - VIETNAMESE CONVERTER                  ║
║      Chuyển đổi PDF sang Word DOCX - Giữ nguyên 100% định dạng       ║
╚══════════════════════════════════════════════════════════════════════╝
    """
    print(banner)


def convert_single_file(pdf_path: str, output_path: str, options: ConversionOptions) -> bool:
    print(f"\n📄 Đang kiểm tra tệp: {os.path.basename(pdf_path)}")
    info = get_pdf_info(pdf_path, password=options.password)
    
    if info.get("error"):
        print(f"❌ Lỗi: {info['error']}")
        return False

    print(f"   • Dung lượng: {info['file_size_formatted']}")
    print(f"   • Tổng số trang: {info['total_pages']}")
    if info.get("is_scanned"):
        print("   ⚠️ Lưu ý: Tệp dường như là file scan dạng ảnh chụp. Nội dung ảnh sẽ được giữ nguyên.")

    # Phân tích dải trang nếu có
    if hasattr(options, '_raw_pages_str') and options._raw_pages_str:
        options.pages = parse_page_range(options._raw_pages_str, info['total_pages'])
        if options.pages:
            print(f"   • Trang được chọn: {[p + 1 for p in options.pages]}")

    def cli_progress(percent: float, message: str):
        bar_len = 30
        filled = int(bar_len * percent)
        bar = '█' * filled + '░' * (bar_len - filled)
        sys.stdout.write(f"\r   [{bar}] {percent * 100:5.1f}% | {message[:45]:<45}")
        sys.stdout.flush()

    converter = PDFToDocxConverter()
    result = converter.convert(
        pdf_path=pdf_path,
        docx_path=output_path,
        options=options,
        progress_callback=cli_progress
    )
    
    print()  # Xuống dòng sau progress bar
    if result.success:
        print(f"✅ Hoàn thành xuất sắc trong {result.elapsed_time:.2f}s!")
        print(f"📁 Tệp Word đã lưu tại: {result.docx_path}")
        return True
    else:
        print(f"❌ Thất bại: {result.error_message}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description="Chuyển đổi file PDF sang Word DOCX chất lượng cao, giữ nguyên bố cục & font tiếng Việt."
    )
    parser.add_argument("input", help="Đường dẫn đến tệp PDF hoặc thư mục chứa các tệp PDF cần chuyển đổi.")
    parser.add_argument("-o", "--output", help="Đường dẫn tệp DOCX đầu ra hoặc thư mục lưu kết quả.", default=None)
    parser.add_argument("-p", "--pages", help="Dải trang cần chuyển đổi (ví dụ: '1-5', '1,3,7', hoặc 'all'). Mặc định: all.", default=None)
    parser.add_argument("-q", "--quality", choices=["high", "standard"], default="high",
                        help="Chất lượng trích xuất hình ảnh: high (300 DPI - mặc định), standard (150 DPI).")
    parser.add_argument("--multi", action="store_true", help="Kích hoạt xử lý đa luồng (nhanh hơn cho file dài).")
    parser.add_argument("--password", help="Mật khẩu tệp PDF (nếu file bị khóa).", default=None)
    parser.add_argument("--open", action="store_true", help="Tự động mở file/thư mục kết quả sau khi hoàn tất.")

    args = parser.parse_args()

    print_banner()

    input_path = os.path.abspath(args.input)
    if not os.path.exists(input_path):
        print(f"❌ Không tìm thấy đường dẫn: {input_path}")
        sys.exit(1)

    dpi_ratio = 4.0 if args.quality == "high" else 2.5
    options = ConversionOptions(
        image_dpi_ratio=dpi_ratio,
        multi_processing=args.multi,
        password=args.password
    )
    # Lưu lại chuỗi trang thô để xử lý cho từng file nếu chạy hàng loạt
    options._raw_pages_str = args.pages

    # Trường hợp 1: Chuyển đổi 1 tệp PDF
    if os.path.isfile(input_path):
        if not input_path.lower().endswith(".pdf"):
            print("❌ Tệp đầu vào phải có định dạng .pdf")
            sys.exit(1)
            
        out_file = args.output
        if out_file and os.path.isdir(out_file):
            base_name = os.path.splitext(os.path.basename(input_path))[0]
            out_file = os.path.join(out_file, f"{base_name}.docx")
            
        success = convert_single_file(input_path, out_file, options)
        if success and args.open:
            actual_out = out_file if out_file else f"{os.path.splitext(input_path)[0]}.docx"
            os.startfile(actual_out)

    # Trường hợp 2: Chuyển đổi toàn bộ thư mục PDF
    elif os.path.isdir(input_path):
        pdf_files = [
            os.path.join(input_path, f)
            for f in os.listdir(input_path)
            if f.lower().endswith(".pdf")
        ]
        
        if not pdf_files:
            print(f"⚠️ Không tìm thấy tệp .pdf nào trong thư mục: {input_path}")
            sys.exit(0)
            
        print(f"🔍 Tìm thấy {len(pdf_files)} tệp PDF trong thư mục. Bắt đầu xử lý hàng loạt...")
        
        out_dir = args.output if (args.output and os.path.isdir(args.output)) else input_path
        if args.output and not os.path.exists(args.output):
            os.makedirs(args.output, exist_ok=True)
            out_dir = args.output

        success_count = 0
        total_start = time.perf_counter()

        for idx, pdf in enumerate(pdf_files, start=1):
            print(f"\n[{idx}/{len(pdf_files)}] ----------------------------------------")
            base_name = os.path.splitext(os.path.basename(pdf))[0]
            out_docx = os.path.join(out_dir, f"{base_name}.docx")
            if convert_single_file(pdf, out_docx, options):
                success_count += 1

        total_elapsed = time.perf_counter() - total_start
        print(f"\n========================================================")
        print(f"🎉 Hoàn thành xử lý hàng loạt!")
        print(f"   • Thành công: {success_count}/{len(pdf_files)} tệp")
        print(f"   • Tổng thời gian: {total_elapsed:.2f} giây")
        print(f"   • Thư mục lưu: {out_dir}")
        print(f"========================================================")

        if args.open:
            os.startfile(out_dir)


if __name__ == "__main__":
    main()
