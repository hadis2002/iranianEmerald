"""Bilingual transactional email registry. Business services pass events and data only."""

from __future__ import annotations

import logging
from html import escape

log = logging.getLogger(__name__)
BRAND = "Iranian Emerald"

EVENTS: dict[str, dict[str, dict[str, str]]] = {
    "NegotiationUpdated": {
        "en": {"subject":"Private trade update","title":"Your private trade room was updated","body":"Sign in to review the new message, proposal or meeting. A message alone does not confirm an agreement."},
        "fa": {"subject":"به‌روزرسانی مذاکره خصوصی","title":"اتاق تجارت خصوصی شما به‌روز شد","body":"برای بررسی پیام، پیشنهاد یا جلسه جدید وارد حساب شوید. پیام به‌تنهایی به معنی تأیید توافق نیست."},
    },
    "UserRegistered": {
        "en": {"subject": "New customer account", "title": "A new customer registered", "body": "Review the account in the administration panel."},
        "fa": {"subject": "حساب مشتری جدید", "title": "کاربر جدیدی ثبت‌نام کرد", "body": "حساب را در پنل مدیریت بررسی کنید."},
    },
    "OrderCreated": {
        "en": {"subject": "Order received", "title": "Your order has been received", "body": "Order {order} is now registered."},
        "fa": {"subject": "سفارش دریافت شد", "title": "سفارش شما دریافت شد", "body": "سفارش {order} با موفقیت ثبت شد."},
    },
    "OrderStatusChanged": {
        "en": {"subject": "Order status updated", "title": "Your order status changed", "body": "Order {order} is now {status}."},
        "fa": {"subject": "تغییر وضعیت سفارش", "title": "وضعیت سفارش شما تغییر کرد", "body": "وضعیت سفارش {order} به {status} تغییر کرد."},
    },
    "OrderTracking": {
        "en": {"subject": "Order tracking details", "title": "Your order tracking details", "body": "Order number: {order}\nTracking token: {tracking_token}\nTrack your order: {tracking_url}"},
        "fa": {"subject": "اطلاعات پیگیری سفارش", "title": "اطلاعات پیگیری سفارش شما", "body": "شماره سفارش: {order}\nرمز پیگیری: {tracking_token}\nپیگیری سفارش: {tracking_url}"},
    },
    "PaymentReceiptSubmitted": {
        "en": {"subject": "Payment receipt received", "title": "We received your payment receipt", "body": "The receipt for order {order} is awaiting review."},
        "fa": {"subject": "رسید پرداخت دریافت شد", "title": "رسید پرداخت شما دریافت شد", "body": "رسید سفارش {order} در انتظار بررسی است."},
    },
    "PaymentReceiptApproved": {
        "en": {"subject": "Payment approved", "title": "Your payment was approved", "body": "Payment for order {order} has been approved."},
        "fa": {"subject": "پرداخت تأیید شد", "title": "پرداخت شما تأیید شد", "body": "پرداخت سفارش {order} تأیید شد."},
    },
    "PaymentReceiptRejected": {
        "en": {"subject": "Payment needs attention", "title": "Your payment receipt was not approved", "body": "Please review the payment information for order {order}."},
        "fa": {"subject": "پرداخت نیازمند بررسی است", "title": "رسید پرداخت تأیید نشد", "body": "لطفاً اطلاعات پرداخت سفارش {order} را بررسی کنید."},
    },
    "PaymentSucceeded": {
        "en": {"subject": "Payment approved", "title": "Your payment was approved", "body": "Payment for order {order} has been approved."},
        "fa": {"subject": "پرداخت تأیید شد", "title": "پرداخت شما تأیید شد", "body": "پرداخت سفارش {order} تأیید شد."},
    },
    "PaymentFailed": {
        "en": {"subject": "Payment needs attention", "title": "Your payment was not approved", "body": "Please review the payment information for order {order}."},
        "fa": {"subject": "پرداخت نیازمند بررسی است", "title": "پرداخت شما تأیید نشد", "body": "لطفاً اطلاعات پرداخت سفارش {order} را بررسی کنید."},
    },
    "TicketCreated": {
        "en": {"subject": "Support request received", "title": "Your support request is open", "body": "We received your support request."},
        "fa": {"subject": "درخواست پشتیبانی دریافت شد", "title": "درخواست پشتیبانی شما ثبت شد", "body": "درخواست شما دریافت شد و در حال بررسی است."},
    },
    "TicketReplyCreated": {
        "en": {"subject": "New support reply", "title": "There is a new reply on your request", "body": "Open your account to read the latest reply."},
        "fa": {"subject": "پاسخ جدید پشتیبانی", "title": "پاسخ جدیدی برای درخواست شما ثبت شد", "body": "برای مشاهده پاسخ جدید به حساب خود مراجعه کنید."},
    },
    "WholesaleRequestCreated": {
        "en": {"subject": "Wholesale request received", "title": "Your wholesale request was received", "body": "Request {number} is awaiting review."},
        "fa": {"subject": "درخواست عمده دریافت شد", "title": "درخواست خرید عمده شما دریافت شد", "body": "درخواست {number} در انتظار بررسی است."},
    },
    "ExportRequestCreated": {
        "en": {"subject": "Export request received", "title": "Your export request was received", "body": "Request {number} is awaiting review."},
        "fa": {"subject": "درخواست صادرات دریافت شد", "title": "درخواست صادرات شما دریافت شد", "body": "درخواست {number} در انتظار بررسی است."},
    },
    "WholesaleQuoted": {
        "en": {"subject": "Wholesale quotation ready", "title": "Your quotation is ready", "body": "Quotation {quote} is ready for request {request}."},
        "fa": {"subject": "پیشنهاد قیمت عمده آماده است", "title": "پیشنهاد قیمت شما آماده است", "body": "پیشنهاد {quote} برای درخواست {request} آماده است."},
    },
    "ExportQuoted": {
        "en": {"subject": "Export quotation ready", "title": "Your export quotation is ready", "body": "Quotation {quote} is ready for request {request}."},
        "fa": {"subject": "پیشنهاد صادرات آماده است", "title": "پیشنهاد صادرات شما آماده است", "body": "پیشنهاد {quote} برای درخواست {request} آماده است."},
    },
    "ProformaInvoiceCreated": {
        "en": {"subject": "Proforma invoice ready", "title": "Your proforma invoice is ready", "body": "Document {proforma} is ready in your account."},
        "fa": {"subject": "پیش‌فاکتور آماده است", "title": "پیش‌فاکتور شما آماده است", "body": "سند {proforma} در حساب شما آماده است."},
    },
    "WholesaleRequestStatusChanged": {
        "en": {"subject": "Wholesale request updated", "title": "Your request was updated", "body": "The latest status is {status}."},
        "fa": {"subject": "به‌روزرسانی درخواست عمده", "title": "درخواست شما به‌روزرسانی شد", "body": "آخرین وضعیت درخواست: {status}."},
    },
    "ExportRequestStatusChanged": {
        "en": {"subject": "Export request updated", "title": "Your request was updated", "body": "The latest status is {status}."},
        "fa": {"subject": "به‌روزرسانی درخواست صادرات", "title": "درخواست شما به‌روزرسانی شد", "body": "آخرین وضعیت درخواست: {status}."},
    },
    "ContactMessage": {
        "en": {"subject": "New contact message", "title": "A new contact message arrived", "body": "Review the message in the administration panel."},
        "fa": {"subject": "پیام تماس جدید", "title": "پیام تماس جدیدی دریافت شد", "body": "پیام را در پنل مدیریت بررسی کنید."},
    },
}


class Safe(dict):
    def __missing__(self, key: str) -> str:
        return "—"


def render_layout(locale: str, subject: str, title: str, body: str, *, action_url: str | None = None) -> tuple[str, str, str]:
    loc = locale if locale in {"fa", "en"} else "en"
    direction, align = ("rtl", "right") if loc == "fa" else ("ltr", "left")
    footer = "تمامی حقوق محفوظ است." if loc == "fa" else "All rights reserved."
    automated = (
        "این یک ایمیل خودکار درباره حساب یا سفارش شما در فروشگاه است."
        if loc == "fa"
        else "This is an automated email about your account or order at our store."
    )
    plain = f"{BRAND}\n\n{title}\n\n{body}\n\n{automated}\n\n© {BRAND}. {footer}\n"
    action = ""
    if action_url:
        label = "مشاهده جزئیات" if loc == "fa" else "View details"
        action = f'<p style="margin:24px 0 0"><a href="{escape(action_url, quote=True)}" style="display:inline-block;background:#6e3a42;color:#fff;text-decoration:none;padding:12px 20px;border-radius:999px">{label}</a></p>'
        plain += f"\n{action_url}\n"
    html = f'''<!doctype html><html lang="{loc}" dir="{direction}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}</title></head><body style="margin:0;background:#f7f3ed;color:#2c241e;font-family:Tahoma,Arial,sans-serif"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:24px 12px"><table role="presentation" width="560" style="width:100%;max-width:560px;background:#fffdf9;border:1px solid #e6dccf;border-radius:18px"><tr><td style="height:4px;background:#a77b51"></td></tr><tr><td dir="{direction}" style="padding:32px;text-align:{align}"><p style="margin:0 0 22px;color:#8f6947;font-size:13px;font-weight:700;text-align:center">{BRAND}</p><h1 style="margin:0 0 14px;font-size:23px;line-height:1.45">{escape(title)}</h1><p style="margin:0;color:#6f6258;font-size:15px;line-height:1.9">{escape(body).replace(chr(10), '<br>')}</p>{action}</td></tr><tr><td style="padding:17px;background:#2c241e;color:#d9c8b7;text-align:center;font-size:12px">{escape(automated)}<br>© {BRAND}. {footer}</td></tr></table></td></tr></table></body></html>'''
    return f"{BRAND} | {subject}", plain, html


def render_event_email(event: str, locale: str, data: dict | None = None, fallback_title: str = "", fallback_body: str = "") -> tuple[str, str, str]:
    loc = locale if locale in {"fa", "en"} else "en"
    translations = EVENTS.get(event)
    if not translations or "fa" not in translations or "en" not in translations:
        log.error("Email event has incomplete translations event=%s; using complete English fallback", event)
        return render_layout("en", fallback_title or event, fallback_title or event, fallback_body)
    copy = translations[loc]
    values = Safe(data or {})
    return render_layout(loc, copy["subject"].format_map(values), copy["title"].format_map(values), copy["body"].format_map(values))
