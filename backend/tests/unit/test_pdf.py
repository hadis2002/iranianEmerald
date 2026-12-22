from io import BytesIO

import pytest
from pypdf import PdfReader

from app.services.pdf_renderer import KINDS, Text, register_fonts, render


@pytest.mark.parametrize("language", ["fa", "en", "ar", "tr"])
@pytest.mark.parametrize("kind", KINDS)
def test_pdf_templates_embedded_fonts_and_a4(kind, language):
    payload = {
        "kind": kind,
        "number": "QA-2026-001",
        "revision": 2,
        "date": "2026-12-21",
        "order": "QA-ORDER",
        "seller": "QA seller | فروشنده آزمایشی",
        "buyer": {"name": "QA buyer | خریدار آزمایشی", "city": "İstanbul"},
        "items": [
            {
                "quantity": 5,
                "weight_g": 1000,
                "packaging_code": "export",
                "unit_price": "25.50",
                "line_total": "127.50",
            }
        ],
        "subtotal": "127.50",
        "shipping": "10.00",
        "additional_costs": "0.00",
        "total": "137.50",
        "currency": "USD",
        "terms": "پیش‌نویس برای بررسی طرفین. This is a draft for review. مسودة للمراجعة. İnceleme için taslak.",
        "incoterm": "CIP",
        "named_place": "İstanbul",
        "reference": "QA-REF-001",
        "packages": 5,
        "gross_g": 5500,
        "net_g": 5000,
        "cartons": 1,
        "dimensions_cm": "20 × 30 × 40",
        "materials": "QA carton",
        "marks": "QA-1",
    }
    data = render(payload, language)
    reader = PdfReader(BytesIO(data), strict=True)
    assert len(reader.pages) == 1
    assert all(abs(float(page.mediabox.width) - 595.276) < 1 for page in reader.pages)
    if kind != "packing":
        assert "137.50" in reader.pages[0].extract_text()
    fonts = reader.pages[0]["/Resources"]["/Font"].get_object()
    assert any(font.get_object().get("/FontDescriptor") for font in fonts.values())


def test_long_rtl_text_wraps_and_splits_without_overflow():
    register_fonts()
    block = Text(("شرایط بررسی خریدار و فروشنده. " * 120) + "X" * 250, rtl=True)
    block.wrap(190, 600)
    from reportlab.pdfbase import pdfmetrics

    assert all(
        pdfmetrics.stringWidth(block.display(line), block.font, block.size) <= 190
        for line in block.lines
    )
    assert len(block.split(190, 150)) == 2
