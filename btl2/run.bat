@echo off
chcp 65001 >nul
title PDF sang Word DOCX Pro - Khởi chạy phần mềm
echo ======================================================================
echo           PHẦN MỀM CHUYỂN ĐỔI PDF SANG WORD DOCX PRO
echo           Bảo toàn 100%% bố cục & Hỗ trợ tiếng Việt có dấu
echo ======================================================================
echo.

where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [LỖI] Không tìm thấy Python trong hệ thống!
    echo Vui lòng cài đặt Python (phiên bản 3.9 trở lên) và tích chọn "Add Python to PATH".
    echo Tải Python tại: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [*] Đang kiểm tra thư viện phụ thuộc...
python -c "import pdf2docx, customtkinter, docx, fitz" >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [*] Đang tự động cài đặt các thư viện cần thiết (pdf2docx, customtkinter, python-docx...)...
    pip install -r requirements.txt
    if %ERRORLEVEL% NEQ 0 (
        echo [LỖI] Cài đặt thư viện thất bại! Vui lòng kiểm tra kết nối mạng.
        pause
        exit /b 1
    )
)

echo [*] Đang khởi chạy giao diện phần mềm...
python app.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [LỖI] Phần mềm đã dừng lại với mã lỗi %ERRORLEVEL%.
    pause
)

