"""Synthetic visual QA samples, never transaction or production data."""

from pathlib import Path

from app.services.pdf_renderer import KINDS, render

output = Path("/evidence/output/pdf")
output.mkdir(parents=True, exist_ok=True)
for language in ("fa", "en", "ar", "tr"):
    for kind in KINDS:
        payload = {
            "kind": kind,
            "number": "QA-2026-001",
            "revision": 2,
            "date": "2026-12-21",
            "order": "QA-ORDER",
            "seller": {
                "name": "QA Seller | فروشنده آزمایشی",
                "email": "seller@example.invalid",
                "city": "Damghan",
            },
            "buyer": {
                "name": "QA Buyer | خریدار آزمایشی",
                "email": "buyer@example.invalid",
                "city": "İstanbul",
            },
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
            "terms": "پیش‌نویس برای بررسی طرفین. این سند آزمایشی است و معامله واقعی نیست.\nThis synthetic example is for visual QA only.\nمسودة تجريبية للمراجعة وليست معاملة حقيقية.\nBu örnek yalnızca görsel test içindir.",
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
            "notes": "QA - NOT A REAL TRANSACTION",
        }
        if kind in {"payment_receipt", "refund_receipt"}:
            payload = {
                key: value
                for key, value in payload.items()
                if key
                in {
                    "kind",
                    "number",
                    "revision",
                    "date",
                    "order",
                    "seller",
                    "buyer",
                    "total",
                    "currency",
                    "reference",
                    "notes",
                }
            }
            payload["method"] = "QA bank transfer"
        elif kind == "packing":
            for key in (
                "subtotal",
                "shipping",
                "additional_costs",
                "total",
                "currency",
                "incoterm",
                "named_place",
                "terms",
                "reference",
            ):
                payload.pop(key, None)
        (output / f"{kind}-{language}.pdf").write_bytes(render(payload, language))
print("Rendered 28 synthetic A4 PDF samples")
