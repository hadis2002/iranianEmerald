from io import BytesIO

from PIL import Image
from pypdf import PdfWriter


def receipt_bytes():
    buf = BytesIO()
    Image.new("RGB", (4, 4), "white").save(buf, "JPEG")
    return buf.getvalue()


def sample_pdf():
    buf = BytesIO()
    writer = PdfWriter()
    writer.add_blank_page(width=400, height=600)
    writer.write(buf)
    return buf.getvalue()
