"""
Tạo các tệp PDF mẫu có cấu trúc phức tạp bằng Tiếng Việt
(Bảng biểu, tiêu đề, căn lề, font chữ, danh sách) để kiểm thử độ chính xác.
"""

import os
import fitz

def create_sample_administrative_doc(output_path="mau_van_ban_tieng_viet.pdf"):
    doc = fitz.open()
    page = doc.new_page(width=595, height=842) # A4
    
    font_arial = "C:/Windows/Fonts/arial.ttf"
    font_times = "C:/Windows/Fonts/times.ttf"
    
    page.insert_font(fontname="ArialVN", fontfile=font_arial)
    page.insert_font(fontname="TimesVN", fontfile=font_times)
    
    # 1. Header Quốc hiệu & Tiêu ngữ (Căn giữa)
    page.insert_text((180, 50), "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", fontname="TimesVN", fontsize=12, color=(0, 0, 0))
    page.insert_text((220, 68), "Độc lập - Tự do - Hạnh phúc", fontname="TimesVN", fontsize=12, color=(0, 0, 0))
    page.draw_line((210, 75), (385, 75), color=(0, 0, 0), width=1)
    
    # Số hiệu bên trái
    page.insert_text((50, 95), "Số: 128/QĐ-BGDĐT", fontname="TimesVN", fontsize=11)
    page.insert_text((350, 95), "Hà Nội, ngày 08 tháng 11 năm 2026", fontname="TimesVN", fontsize=11)
    
    # Tiêu đề quyết định
    page.insert_text((230, 130), "QUYẾT ĐỊNH", fontname="TimesVN", fontsize=14, color=(0, 0, 0))
    page.insert_text((120, 150), "Về việc ban hành quy chế bảo toàn định dạng tài liệu số", fontname="TimesVN", fontsize=12)
    
    # Đoạn văn bản
    body = (
        "Căn cứ vào Luật Công nghệ Thông tin và các quy định hiện hành về quản lý văn bản số;\n"
        "Nhằm nâng cao chất lượng lưu trữ, chuyển đổi số và bảo đảm tính toàn vẹn của văn bản,\n"
        "Bộ trưởng Bộ Giáo dục và Đào tạo quyết định công nhận kết quả thử nghiệm chuyển đổi PDF."
    )
    rect_body = fitz.Rect(50, 175, 545, 240)
    page.insert_textbox(rect_body, body, fontname="TimesVN", fontsize=11)
    
    # 2. Bảng biểu danh sách (Kẻ bảng lưới 4 cột, 4 hàng)
    top_y = 250
    row_h = 28
    col_x = [50, 90, 260, 390, 545]
    
    # Vẽ các đường ngang
    for i in range(5):
        y = top_y + i * row_h
        page.draw_line((col_x[0], y), (col_x[-1], y), color=(0, 0, 0), width=1)
    # Vẽ các đường dọc
    for x in col_x:
        page.draw_line((x, top_y), (x, top_y + 4 * row_h), color=(0, 0, 0), width=1)
        
    # Tiêu đề bảng
    page.insert_text((60, top_y + 18), "STT", fontname="TimesVN", fontsize=10)
    page.insert_text((105, top_y + 18), "Họ và tên thí sinh", fontname="TimesVN", fontsize=10)
    page.insert_text((275, top_y + 18), "Ngành đăng ký", fontname="TimesVN", fontsize=10)
    page.insert_text((410, top_y + 18), "Kết quả xét tuyển", fontname="TimesVN", fontsize=10)
    
    # Hàng 1
    page.insert_text((65, top_y + row_h + 18), "1", fontname="TimesVN", fontsize=10)
    page.insert_text((100, top_y + row_h + 18), "Nguyễn Văn Hoàng Long", fontname="TimesVN", fontsize=10)
    page.insert_text((270, top_y + row_h + 18), "Khoa học Máy tính", fontname="TimesVN", fontsize=10)
    page.insert_text((410, top_y + row_h + 18), "Trúng tuyển (Xuất sắc)", fontname="TimesVN", fontsize=10)
    
    # Hàng 2
    page.insert_text((65, top_y + 2*row_h + 18), "2", fontname="TimesVN", fontsize=10)
    page.insert_text((100, top_y + 2*row_h + 18), "Trần Thị Quỳnh Như", fontname="TimesVN", fontsize=10)
    page.insert_text((270, top_y + 2*row_h + 18), "Trí tuệ Nhân tạo", fontname="TimesVN", fontsize=10)
    page.insert_text((410, top_y + 2*row_h + 18), "Trúng tuyển", fontname="TimesVN", fontsize=10)
    
    # Hàng 3
    page.insert_text((65, top_y + 3*row_h + 18), "3", fontname="TimesVN", fontsize=10)
    page.insert_text((100, top_y + 3*row_h + 18), "Phạm Đức Thắng", fontname="TimesVN", fontsize=10)
    page.insert_text((270, top_y + 3*row_h + 18), "Kỹ thuật Dữ liệu", fontname="TimesVN", fontsize=10)
    page.insert_text((410, top_y + 3*row_h + 18), "Trúng tuyển", fontname="TimesVN", fontsize=10)
    
    # 3. Danh sách gạch đầu dòng
    list_text = (
        "Điều 1. Các thí sinh có tên trong danh sách trên có trách nhiệm hoàn thành hồ sơ trước 17h00.\n"
        "Điều 2. Văn phòng và các phòng ban trực thuộc chịu trách nhiệm thi hành quyết định này."
    )
    rect_list = fitz.Rect(50, top_y + 4 * row_h + 20, 545, 450)
    page.insert_textbox(rect_list, list_text, fontname="TimesVN", fontsize=11)
    
    # 4. Phần chữ ký bên phải
    page.insert_text((380, 500), "BỘ TRƯỞNG", fontname="TimesVN", fontsize=12)
    page.insert_text((350, 520), "(Ký, ghi rõ họ tên và đóng dấu)", fontname="TimesVN", fontsize=10)
    page.insert_text((375, 590), "Nguyễn Kim Sơn", fontname="TimesVN", fontsize=12)

    doc.save(output_path)
    doc.close()
    print(f"Đã tạo tệp mẫu thành công: {output_path}")

if __name__ == "__main__":
    create_sample_administrative_doc()

