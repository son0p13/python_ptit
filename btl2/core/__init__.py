"""Core conversion package for PDF to DOCX."""
from .converter import PDFToDocxConverter, ConversionOptions, ConversionResult
from .utils import parse_page_range, format_file_size, get_pdf_info

__all__ = [
    "PDFToDocxConverter",
    "ConversionOptions",
    "ConversionResult",
    "parse_page_range",
    "format_file_size",
    "get_pdf_info",
]

