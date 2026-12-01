# Phần Mềm Chuyển Đổi PDF Sang Word DOCX Pro (Chuẩn Tiếng Việt & Bố Cục)

Phần mềm chuyên nghiệp được phát triển bằng **Python**, cho phép chuyển đổi tài liệu từ định dạng **PDF sang Word (.docx)** với độ chính xác cao nhất, bảo toàn **100% bố cục gốc** và hỗ trợ hoàn hảo **Tiếng Việt có dấu** (Unicode UTF-8).

---

## 🌟 Điểm Nổi Bật & Tính Năng Chính

1. **Bảo toàn bố cục tài liệu (High-Fidelity Layout):**
   - **Đoạn văn & Căn lề:** Tự động nhận diện lề trang, tiêu đề trên/dưới (header/footer), khoảng cách dòng, thụt đầu dòng và căn lề (trái, phải, giữa, đều hai bên).
   - **Bảng biểu phức tạp (Tables):** Nhận diện chính xác cả bảng có đường kẻ viền (*lattice table*) lẫn bảng không viền (*stream table*), bảo toàn cấu trúc hàng/cột và nội dung từng ô.
   - **Hình ảnh & Đồ họa Vector:** Trích xuất ảnh nguyên bản với độ phân giải cao (lên tới 300 DPI), giữ nguyên vị trí ảnh inline và float.
   - **Định dạng phông chữ:** Giữ nguyên cỡ chữ, màu sắc chữ, in đậm (*Bold*), in nghiêng (*Italic*), gạch chân (*Underline*).

2. **Hỗ trợ Tiếng Việt toàn diện (Vietnamese UTF-8 Ready):**
   - Giải mã bảng ký tự **ToUnicode CMap** và font nhúng trong PDF, xử lý triệt để toàn bộ 134 ký tự tiếng Việt có dấu (`ă, â, đ, ê, ô, ơ, ư, á, à, ả, ã, ạ...`).
   - Khắc phục hoàn toàn tình trạng mất dấu, lỗi font `???`, hay ô vuông trắng (*tofu*) khi mở trên Microsoft Word.

3. **Giao diện Desktop hiện đại (Modern GUI):**
   - Xây dựng trên nền tảng **CustomTkinter** với phong cách thiết kế hiện đại, hỗ trợ chế độ **Giao diện Tối (Dark Mode)** và **Giao diện Sáng (Light Mode)**.
   - Hỗ trợ **kéo & thả (Drag and Drop)** tệp hoặc cả thư mục PDF từ File Explorer vào ứng dụng.
   - Hỗ trợ xử lý hàng loạt nhiều tệp cùng lúc với hàng đợi trực quan.
   - Hiển thị thanh tiến trình (% hoàn thành) và nhật ký chi tiết từng bước (bóc tách trang, nhận diện bảng biểu, tạo tệp Word).
   - Chạy trên luồng nền (*Background Thread*), đảm bảo giao diện luôn mượt mà, không bao giờ bị đơ hay "Not Responding".

4. **Giao diện dòng lệnh mạnh mẽ (CLI):**
   - Dễ dàng tích hợp vào hệ thống tự động hóa hoặc chạy hàng loạt từ terminal.

---

## 📁 Cấu Trúc Mã Nguồn

```text
d:\python\btl2\
│
├── core/                           # Nhân xử lý chuyển đổi
│   ├── __init__.py
│   ├── converter.py                # Engine phân tích layout & tạo file DOCX
│   └── utils.py                    # Tiện ích đọc metadata, tách trang, định dạng size
│
├── gui/                            # Giao diện người dùng đồ họa (GUI)
│   ├── __init__.py
│   └── main_window.py              # Cửa sổ chính CustomTkinter (Drag & Drop, Queue)
│
├── app.py                          # Điểm khởi chạy phần mềm có giao diện
├── cli.py                          # Điểm khởi chạy giao diện dòng lệnh
├── run.bat                         # Phím tắt 1-click khởi chạy nhanh trên Windows
├── generate_test_samples.py        # Kịch bản tạo PDF mẫu tiếng Việt để kiểm thử
├── mau_van_ban_tieng_viet.pdf      # Tệp PDF mẫu thực tế
├── requirements.txt                # Danh sách thư viện phụ thuộc
└── README.md                       # Hướng dẫn chi tiết
```

---

## 🚀 Hướng Dẫn Cài Đặt

### 1. Yêu cầu hệ thống
- **Hệ điều hành:** Windows 10/11, macOS hoặc Linux.
- **Python:** Phiên bản 3.9 trở lên (đã kiểm thử tương thích hoàn toàn trên Python 3.14).

### 2. Cài đặt các thư viện cần thiết
Mở terminal (PowerShell hoặc Command Prompt) tại thư mục dự án và chạy lệnh:

```bash
pip install -r requirements.txt
```

---

## 💻 Hướng Dẫn Sử Dụng

### Cách 1: Khởi chạy Giao diện Đồ họa (GUI)

- **Cách nhanh nhất trên Windows:** Nhấp đúp chuột vào tệp `run.bat`.
- **Hoặc chạy qua lệnh:**
  ```bash
  python app.py
  ```

#### Các bước thao tác trên giao diện:
1. **Thêm tệp PDF:** Nhấn `➕ Thêm tệp PDF` hoặc kéo thả trực tiếp tệp PDF từ máy tính vào cửa sổ phần mềm. Bạn cũng có thể nhấn `📁 Thêm cả thư mục` để xử lý toàn bộ PDF trong một thư mục.
2. **Chọn dải trang:** 
   - Chọn *Tất cả các trang*, hoặc
   - Chọn *Tùy chọn trang* và nhập dải trang (ví dụ: `1-5, 8, 10`).
3. **Chọn nơi lưu kết quả:** 
   - *Lưu cùng thư mục với file PDF gốc*, hoặc
   - *Thư mục riêng* (bấm Duyệt để chọn).
4. **Bắt đầu:** Nhấn nút **🚀 BẮT ĐẦU CHUYỂN ĐỔI**. Thanh tiến trình sẽ hiển thị từng bước xử lý theo thời gian thực.
5. Khi hoàn tất, ứng dụng sẽ có thông báo và bạn có thể bấm **📂 Mở thư mục kết quả** để xem ngay file Word.

---

### Cách 2: Sử dụng Dòng lệnh (CLI)

Chạy tệp `cli.py` với các tham số:

#### Chuyển đổi một tệp đơn lẻ:
```bash
python cli.py tailieu.pdf
```
*(Kết quả sẽ tự động lưu thành `tailieu.docx` cùng thư mục).*

#### Chuyển đổi và chỉ định tên tệp đầu ra:
```bash
python cli.py tailieu.pdf -o ketqua.docx
```

#### Chỉ chuyển đổi một số trang cụ thể (ví dụ trang 1 đến 5 và trang 8):
```bash
python cli.py tailieu.pdf -p "1-5, 8"
```

#### Chuyển đổi toàn bộ tệp PDF trong một thư mục:
```bash
python cli.py D:\DuLieuPDF\ -o D:\KetQuaWord\
```

#### Xem toàn bộ các tùy chọn hỗ trợ:
```bash
python cli.py --help
```

---

## 🔬 Cơ Chế Kỹ Thuật: Đảm Bảo Giống Hệt & Chuẩn Tiếng Việt

| Thành phần PDF | Giải pháp kỹ thuật | Kết quả trên Word (.docx) |
| :--- | :--- | :--- |
| **Font chữ & Dấu Tiếng Việt** | Sử dụng engine PyMuPDF đọc bảng mã Unicode CMap nhúng trong PDF | Ký tự tiếng Việt chính xác 100%, không bị biến thành `?` hay mất dấu |
| **Bảng biểu kẻ ô (Grid)** | Thuật toán quét hình học phát hiện các đường line giao nhau | Tái tạo thành Table thực trong Word với đầy đủ viền kẻ |
| **Bảng không viền (Stream)** | Phân tích khoảng cách cột văn bản (*whitespace alignment*) | Gom thành bảng trong suốt, giữ các cột thẳng hàng tuyệt đối |
| **Ảnh minh họa** | Trích xuất pixel stream nguyên bản với tỷ lệ scale 300 DPI | Hình ảnh trong Word sắc nét như file PDF gốc |
| **Tiêu đề & Đoạn văn** | Đoạn văn được phân tích lề, thụt dòng, cỡ chữ và khoảng cách dòng | Có thể bôi đen, chỉnh sửa font và gõ thêm chữ như văn bản Word tự soạn |

> [!NOTE]
> **Về tài liệu PDF Scan (ảnh chụp lại từ máy quét):**
> Nếu tài liệu là file scan (bên trong chỉ chứa một bức ảnh chụp, không có lớp chữ số), phần mềm sẽ bảo toàn và trích xuất bức ảnh đó vào file Word giữ nguyên kích thước. Để có thể chỉnh sửa từng chữ trong ảnh chụp scan, cần sử dụng thêm công nghệ nhận diện ký tự quang học (OCR).

---

## 🛡️ Giấy phép & Phát triển

Dự án được viết hoàn toàn bằng Python, dễ dàng mở rộng và tùy biến cho các nhu cầu xử lý văn bản quy mô lớn.

