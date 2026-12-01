"""
Utility functions for PDF to DOCX converter.
Hỗ trợ định dạng trang, kiểm tra thông tin PDF và xử lý tiếng Việt.
"""

import os
import re
import warnings
from typing import List, Optional, Dict, Any

warnings.filterwarnings("ignore", category=FutureWarning, module="fitz")
import fitz  # PyMuPDF


def parse_page_range(range_str: Optional[str], total_pages: int) -> Optional[List[int]]:
    """
    Chuyển đổi chuỗi dải trang (ví dụ '1-5, 8, 10') thành danh sách chỉ số trang (0-indexed).
    Nếu rỗng hoặc 'all'/'tat ca', trả về None (xử lý toàn bộ tài liệu).
    """
    if not range_str or not range_str.strip():
        return None
    
    clean_str = range_str.strip().lower()
    if clean_str in ('all', 'tat ca', 'tất cả', '*'):
        return None
    
    pages = set()
    parts = clean_str.split(',')
    
    for part in parts:
        part = part.strip()
        if not part:
            continue
        
        # Xử lý dạng range "start-end"
        if '-' in part:
            subparts = part.split('-')
            if len(subparts) == 2:
                try:
                    start_str, end_str = subparts[0].strip(), subparts[1].strip()
                    start = int(start_str) if start_str else 1
                    end = int(end_str) if end_str else total_pages
                    
                    # Đảm bảo phạm vi hợp lệ (chuyển sang 0-indexed)
                    start = max(1, min(start, total_pages))
                    end = max(1, min(end, total_pages))
                    if start <= end:
                        for p in range(start, end + 1):
                            pages.add(p - 1)
                    else:
                        for p in range(end, start + 1):
                            pages.add(p - 1)
                except ValueError:
                    continue
        else:
            # Xử lý trang đơn "page"
            try:
                p = int(part)
                if 1 <= p <= total_pages:
                    pages.add(p - 1)
            except ValueError:
                continue
                
    result = sorted(list(pages))
    return result if result else None


def format_file_size(size_bytes: int) -> str:
    """Định dạng dung lượng tệp từ bytes sang B, KB, MB, GB dễ đọc."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"


def get_pdf_info(pdf_path: str, password: Optional[str] = None) -> Dict[str, Any]:
    """
    Trích xuất nhanh siêu dữ liệu (metadata) của tệp PDF:
    - Tổng số trang
    - Tình trạng mã hóa / mật khẩu
    - Tiêu đề, tác giả
    - Đánh giá sơ bộ xem tài liệu là PDF dạng văn bản hay PDF scan
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"Không tìm thấy tệp: {pdf_path}")
        
    file_size = os.path.getsize(pdf_path)
    file_name = os.path.basename(pdf_path)
    
    info: Dict[str, Any] = {
        "file_name": file_name,
        "file_path": pdf_path,
        "file_size": file_size,
        "file_size_formatted": format_file_size(file_size),
        "total_pages": 0,
        "is_encrypted": False,
        "is_scanned": False,
        "has_text": True,
        "title": "",
        "author": "",
        "error": None
    }
    
    try:
        doc = fitz.open(pdf_path)
        if doc.is_encrypted:
            info["is_encrypted"] = True
            if password:
                if not doc.authenticate(password):
                    info["error"] = "Mật khẩu không chính xác."
                    doc.close()
                    return info
            else:
                info["error"] = "Tệp PDF được bảo vệ bằng mật khẩu."
                doc.close()
                return info
                
        info["total_pages"] = len(doc)
        meta = doc.metadata or {}
        info["title"] = meta.get("title", "") or ""
        info["author"] = meta.get("author", "") or ""
        
        # Kiểm tra sơ bộ xem có văn bản hay thuần ảnh (scan)
        sample_pages = min(3, len(doc))
        text_char_count = 0
        image_count = 0
        for i in range(sample_pages):
            page = doc[i]
            text = page.get_text().strip()
            text_char_count += len(text)
            image_count += len(page.get_images())
            
        if text_char_count < 30 and image_count > 0:
            info["is_scanned"] = True
            info["has_text"] = False
            
        doc.close()
    except Exception as e:
        info["error"] = f"Lỗi đọc PDF: {str(e)}"
        
    return info
