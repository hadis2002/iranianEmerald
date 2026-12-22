"""A4 trade documents from frozen data, with embedded fonts and per-line bidi."""

from io import BytesIO
from pathlib import Path

import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Flowable,
    Image,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

COPY = {
    "en": [
        "Proforma Invoice",
        "Invoice",
        "Commercial Invoice",
        "Sales Contract",
        "Packing List",
        "Payment Receipt",
        "Refund Receipt",
        "Seller",
        "Buyer",
        "Description",
        "Packages",
        "Net weight (g)",
        "Unit price / kg",
        "Amount",
        "Subtotal",
        "Shipping",
        "Other charges",
        "Total",
        "Trade terms",
        "Reference",
        "Date",
        "Version",
        "Order",
        "Payment method",
        "Gross weight (g)",
        "Cartons",
        "Dimensions (cm)",
        "Materials",
        "Marks",
        "This document records the transaction. On-site approval is not represented as a qualified digital signature.",
        "Page",
    ],
    "fa": [
        "پیش‌فاکتور",
        "فاکتور",
        "فاکتور تجاری",
        "قرارداد فروش",
        "فهرست بسته‌بندی",
        "رسید پرداخت",
        "رسید بازپرداخت",
        "فروشنده",
        "خریدار",
        "شرح کالا",
        "تعداد بسته",
        "وزن خالص (گرم)",
        "قیمت هر کیلوگرم",
        "مبلغ",
        "جمع کالا",
        "حمل",
        "سایر هزینه‌ها",
        "جمع کل",
        "شرایط معامله",
        "مرجع",
        "تاریخ",
        "نسخه",
        "سفارش",
        "روش پرداخت",
        "وزن ناخالص (گرم)",
        "کارتن",
        "ابعاد (سانتی‌متر)",
        "مواد بسته‌بندی",
        "علائم",
        "این سند سابقه معامله است. تأیید در سایت به عنوان امضای دیجیتال معتبر معرفی نمی‌شود.",
        "صفحه",
    ],
    "ar": [
        "فاتورة أولية",
        "فاتورة",
        "فاتورة تجارية",
        "عقد بيع",
        "قائمة التعبئة",
        "إيصال دفع",
        "إيصال استرداد",
        "البائع",
        "المشتري",
        "وصف المنتج",
        "عدد العبوات",
        "الوزن الصافي (غرام)",
        "السعر لكل كيلوغرام",
        "المبلغ",
        "المجموع الفرعي",
        "الشحن",
        "تكاليف أخرى",
        "الإجمالي",
        "شروط المعاملة",
        "المرجع",
        "التاريخ",
        "الإصدار",
        "الطلب",
        "طريقة الدفع",
        "الوزن الإجمالي (غرام)",
        "الكراتين",
        "الأبعاد (سم)",
        "مواد التعبئة",
        "العلامات",
        "هذا المستند يسجل المعاملة. لا يُقدّم القبول في الموقع بوصفه توقيعاً رقمياً معتمداً.",
        "صفحة",
    ],
    "tr": [
        "Proforma Fatura",
        "Fatura",
        "Ticari Fatura",
        "Satış Sözleşmesi",
        "Çeki Listesi",
        "Ödeme Makbuzu",
        "İade Makbuzu",
        "Satıcı",
        "Alıcı",
        "Ürün açıklaması",
        "Paket adedi",
        "Net ağırlık (g)",
        "Kilogram fiyatı",
        "Tutar",
        "Ara toplam",
        "Nakliye",
        "Diğer giderler",
        "Toplam",
        "Ticari koşullar",
        "Referans",
        "Tarih",
        "Sürüm",
        "Sipariş",
        "Ödeme yöntemi",
        "Brüt ağırlık (g)",
        "Koli",
        "Ölçüler (cm)",
        "Ambalaj malzemeleri",
        "İşaretler",
        "Bu belge işlemi kaydeder. Site içi onay, nitelikli bir dijital imza olarak sunulmaz.",
        "Sayfa",
    ],
}
KINDS = (
    "proforma",
    "invoice",
    "commercial",
    "contract",
    "packing",
    "payment_receipt",
    "refund_receipt",
)
GREEN = colors.HexColor("#6e3a42")
GOLD = colors.HexColor("#c4a574")
INK = colors.HexColor("#2c241e")
PALE = colors.HexColor("#f6f0e6")


def register_fonts():
    if "Emerald" in pdfmetrics.getRegisteredFontNames():
        return
    base = Path("/usr/share/fonts/truetype/dejavu")
    if not base.exists():
        base = Path("C:/Windows/Fonts")
    regular = base / (
        "DejaVuSans.ttf" if (base / "DejaVuSans.ttf").exists() else "arial.ttf"
    )
    bold = base / (
        "DejaVuSans-Bold.ttf"
        if (base / "DejaVuSans-Bold.ttf").exists()
        else "arialbd.ttf"
    )
    pdfmetrics.registerFont(TTFont("Emerald", str(regular)))
    pdfmetrics.registerFont(TTFont("EmeraldBold", str(bold)))


class Text(Flowable):
    """Wrap logical text first; shaping/reordering whole paragraphs reverses line order."""

    def __init__(self, text, rtl=False, size=9, bold=False, color=INK):
        super().__init__()
        self.text = str(text or "")
        self.rtl, self.size, self.color = rtl, size, color
        self.font = "EmeraldBold" if bold else "Emerald"
        self.leading = size * 1.65

    def display(self, value):
        return get_display(
            arabic_reshaper.reshape(value), base_dir="R" if self.rtl else "L"
        )

    def wrap(self, width, height):
        self.width = max(width, 1)
        self.lines = []
        for paragraph in self.text.splitlines() or [""]:
            line = ""
            for word in paragraph.split():
                candidate = (line + " " + word).strip()
                if (
                    line
                    and pdfmetrics.stringWidth(
                        self.display(candidate), self.font, self.size
                    )
                    > self.width
                ):
                    self.lines.append(line)
                    line = ""
                # Long identifiers and addresses must never escape the printable area.
                for char in word:
                    candidate = (line + char) if not line else line + char
                    if (
                        pdfmetrics.stringWidth(
                            self.display(candidate), self.font, self.size
                        )
                        > self.width
                        and line
                    ):
                        self.lines.append(line)
                        line = ""
                    line += char
                line += " "
            self.lines.append(line.strip())
        self.height = len(self.lines) * self.leading
        return self.width, self.height

    def split(self, width, height):
        count = int(height // self.leading)
        if count <= 0 or count >= len(self.lines):
            return []
        first = Text(
            "\n".join(self.lines[:count]),
            self.rtl,
            self.size,
            self.font == "EmeraldBold",
            self.color,
        )
        rest = Text(
            "\n".join(self.lines[count:]),
            self.rtl,
            self.size,
            self.font == "EmeraldBold",
            self.color,
        )
        return [first, rest]

    def draw(self):
        self.canv.setFont(self.font, self.size)
        self.canv.setFillColor(self.color)
        for index, line in enumerate(self.lines):
            y = self.height - (index + 1) * self.leading + self.size * 0.3
            if self.rtl:
                self.canv.drawRightString(self.width, y, self.display(line))
            else:
                self.canv.drawString(0, y, self.display(line))


def person(value):
    if isinstance(value, str):
        return value
    value = value or {}
    return "\n".join(
        str(item)
        for item in [
            value.get("name")
            or " ".join(
                filter(None, [value.get("first_name"), value.get("last_name")])
            ),
            value.get("company"),
            value.get("email"),
            value.get("phone"),
            value.get("country"),
            value.get("city"),
            value.get("address_line") or value.get("line1"),
        ]
        if item
    )


def render(payload, language):
    register_fonts()
    copy = COPY[language]
    rtl = language in {"fa", "ar"}
    output = BytesIO()
    width = A4[0] - 88

    def text(value, **kwargs):
        return Text(value, rtl, **kwargs)

    title = copy[KINDS.index(payload["kind"])]

    def page(canvas, doc):
        canvas.setTitle(title + " | " + payload["number"])
        canvas.setAuthor("Iranian Emerald")
        canvas.setFillColor(GREEN)
        canvas.rect(0, A4[1] - 16, A4[0], 16, fill=1, stroke=0)
        canvas.setStrokeColor(GOLD)
        canvas.setLineWidth(1)
        canvas.line(44, 48, A4[0] - 44, 48)
        canvas.setFont("Emerald", 8)
        canvas.setFillColor(INK)
        notice = text(copy[29], size=6, color=colors.HexColor("#52665D"))
        notice.wrap(width, 30)
        notice.drawOn(canvas, 44, 45 - notice.height)
        canvas.setFont("Emerald", 7)
        canvas.drawString(44, 12, payload["number"])
        canvas.drawRightString(
            A4[0] - 44, 12, Text("", rtl).display(f"{copy[30]} {doc.page}")
        )

    doc = SimpleDocTemplate(
        output,
        pagesize=A4,
        rightMargin=44,
        leftMargin=44,
        topMargin=36,
        bottomMargin=66,
        pageCompression=1,
        invariant=1,
    )
    brand = Table(
        [
            [
                Image(
                    str(
                        Path(__file__).resolve().parents[1]
                        / "assets"
                        / "brand-mark.png"
                    ),
                    width=42,
                    height=42,
                ),
                [
                    Text("IRANIAN EMERALD", False, 20, True, GREEN),
                    Text("DAMGHAN BAKLAVA", False, 8, color=GOLD),
                ],
            ]
        ],
        colWidths=[56, width - 56],
    )
    brand.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    story = [
        brand,
        Spacer(1, 16),
        text(title, size=21, bold=True, color=GREEN),
        Spacer(1, 9),
        text(payload["number"], size=10, bold=True),
        Spacer(1, 12),
    ]
    meta = [
        f"{copy[20]}: {payload.get('date', '')}",
        f"{copy[21]}: {payload.get('revision', 1)}",
    ]
    if payload.get("order"):
        meta.append(f"{copy[22]}: {payload['order']}")
    story.extend([text("   |   ".join(meta), size=8), Spacer(1, 15)])
    parties = [
        [text(copy[7], bold=True, color=GREEN), text(copy[8], bold=True, color=GREEN)],
        [text(person(payload.get("seller"))), text(person(payload.get("buyer")))],
    ]
    if rtl:
        parties = [list(reversed(row)) for row in parties]
    block = Table(parties, colWidths=[width / 2] * 2, hAlign="LEFT")
    block.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), PALE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    story.extend([block, Spacer(1, 20)])
    lines = payload.get("items", [])
    if lines:
        packing = payload["kind"] == "packing"
        headers = [copy[i] for i in ((9, 10, 11) if packing else (9, 10, 11, 12, 13))]
        if payload.get("currency") and not packing:
            headers[3] += " (" + payload["currency"] + ")"
            headers[4] += " (" + payload["currency"] + ")"
        rows = [[text(h, size=7, bold=True, color=GREEN) for h in headers]]
        for line in lines:
            values = [
                line.get("description")
                or {
                    "fa": "باقلوا دامغان",
                    "ar": "بقلاوة دامغان",
                    "en": "Damghan baklava",
                    "tr": "Damgan baklavası",
                }[language],
                line.get("quantity", ""),
                line.get("weight_g", line.get("weight_kg", "")),
                line.get("unit_price", ""),
                line.get("line_total", ""),
            ]
            # Packaging remains the frozen identifier, never a current catalogue lookup.
            if line.get("packaging_code"):
                packaging_title = line.get("packaging_title") or {}
                values[0] += "\n" + (
                    packaging_title.get(language, line["packaging_code"])
                    if isinstance(packaging_title, dict)
                    else str(packaging_title)
                )
            rows.append([text(v, size=8) for v in (values[:3] if packing else values)])
        widths = (
            [width * 0.55, width * 0.2, width * 0.25]
            if packing
            else [width * 0.36, width * 0.12, width * 0.17, width * 0.18, width * 0.17]
        )
        if rtl:
            rows = [list(reversed(row)) for row in rows]
            widths.reverse()
        table = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), PALE),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LINEBELOW", (0, 0), (-1, 0), 1, GREEN),
                    ("LINEBELOW", (0, 1), (-1, -1), 0.4, colors.HexColor("#DCE6DF")),
                    ("TOPPADDING", (0, 0), (-1, -1), 9),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
                ]
            )
        )
        story.extend([table, Spacer(1, 17)])
    for key, label in [
        ("subtotal", 14),
        ("shipping", 15),
        ("additional_costs", 16),
        ("total", 17),
    ]:
        if key in payload and payload["kind"] != "packing":
            total = key == "total"
            story.append(
                text(
                    f"{copy[label]}: {payload[key]} {payload.get('currency', '')}",
                    size=13 if total else 9,
                    bold=total,
                    color=GREEN if total else INK,
                )
            )
    for key, label in [
        ("reference", 19),
        ("method", 23),
        ("packages", 10),
        ("net_g", 11),
        ("gross_g", 24),
        ("cartons", 25),
        ("dimensions_cm", 26),
        ("materials", 27),
        ("marks", 28),
    ]:
        if payload.get(key) is not None:
            story.append(text(f"{copy[label]}: {payload[key]}"))
    if payload.get("incoterm"):
        story.extend(
            [
                Spacer(1, 16),
                text(
                    f"Incoterms® 2020 · {payload['incoterm']} · {payload.get('named_place', '')}",
                    bold=True,
                ),
            ]
        )
    if payload.get("terms"):
        story.extend(
            [
                Spacer(1, 15),
                text(copy[18], bold=True, color=GREEN),
                Spacer(1, 6),
                text(payload["terms"]),
            ]
        )
    if payload.get("notes"):
        story.extend([Spacer(1, 12), text(payload["notes"])])
    doc.build(story, onFirstPage=page, onLaterPages=page)
    return output.getvalue()
