from __future__ import annotations

from html import escape

AUTH_BRAND = "Iranian Emerald"
OTP_SUBJECT = "Iranian Emerald | Your verification code"

OTP_COPY = {
    "en": {"title": "Verify your identity", "intro": "Use the verification code below to securely sign in to your account.", "expiry": "This code is valid for {minutes} minutes.", "security": "For your security, do not share this code with anyone. If you did not request this code, you can safely ignore this email.", "footer": "All rights reserved.", "automated": "This is an automated security email sent because a verification code was requested for this address."},
    "fa": {"title": "تأیید هویت", "intro": "برای ورود امن به حساب خود، کد تأیید زیر را وارد کنید.", "expiry": "این کد تا {minutes} دقیقه معتبر است.", "security": "برای حفظ امنیت، این کد را با هیچ‌کس به اشتراک نگذارید. اگر این درخواست را شما ثبت نکرده‌اید، این ایمیل را نادیده بگیرید.", "footer": "تمامی حقوق محفوظ است.", "automated": "این یک ایمیل امنیتی خودکار است که به دلیل درخواست کد تأیید برای این نشانی ارسال شده است."},
}


def render_otp_email(code: str, locale: str | None = None, expires_minutes: int = 10) -> tuple[str, str, str]:
    loc = "fa" if (locale or "en").split("-")[0].lower() == "fa" else "en"
    copy = OTP_COPY[loc]
    direction, align = ("rtl", "right") if loc == "fa" else ("ltr", "left")
    expiry = copy["expiry"].format(minutes=expires_minutes)
    plain = f"{AUTH_BRAND}\n\n{copy['title']}\n\n{copy['intro']}\n\n{code}\n\n{expiry}\n\n{copy['security']}\n\n{copy['automated']}\n\n© {AUTH_BRAND}. {copy['footer']}\n"
    html = f"""<!doctype html><html lang="{loc}" dir="{direction}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(copy['title'])}</title></head>
<body style="margin:0;padding:0;background:#f7f3ed;color:#2c241e;font-family:Tahoma,Arial,sans-serif;"><div role="article" aria-label="{escape(copy['title'])}" style="padding:24px 12px;">
<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="width:100%;border-collapse:collapse;"><tr><td align="center"><table role="presentation" width="560" cellspacing="0" cellpadding="0" border="0" style="width:100%;max-width:560px;border-collapse:separate;background:#fffdf9;border:1px solid #e6dccf;border-radius:20px;overflow:hidden;">
<tr><td style="height:4px;background:#a77b51;font-size:0;line-height:0;">&nbsp;</td></tr><tr><td dir="{direction}" style="padding:34px 32px 30px;text-align:{align};">
<p style="margin:0 0 24px;color:#8f6947;font-size:13px;font-weight:700;letter-spacing:.08em;text-align:center;">{AUTH_BRAND}</p><h1 style="margin:0 0 12px;color:#2c241e;font-size:24px;line-height:1.35;font-weight:700;text-align:center;">{escape(copy['title'])}</h1>
<p style="margin:0 auto 26px;max-width:420px;color:#6f6258;font-size:15px;line-height:1.8;text-align:center;">{escape(copy['intro'])}</p><table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="border-collapse:separate;"><tr><td dir="ltr" align="center" style="padding:20px 12px;background:#f4ede3;border:1px solid #ddcdbb;border-radius:14px;color:#6e3a42;font-family:Arial,sans-serif;font-size:34px;line-height:1;font-weight:700;letter-spacing:10px;">{escape(code)}</td></tr></table>
<p style="margin:18px 0 0;color:#8f6947;font-size:13px;font-weight:700;line-height:1.6;text-align:center;">{escape(expiry)}</p><p style="margin:26px 0 0;padding-top:22px;border-top:1px solid #eee6dc;color:#796d64;font-size:13px;line-height:1.8;text-align:{align};">{escape(copy['security'])}</p></td></tr>
<tr><td dir="{direction}" style="padding:18px 24px;background:#2c241e;color:#d9c8b7;font-size:12px;line-height:1.6;text-align:center;">{escape(copy['automated'])}<br>© {AUTH_BRAND}. {escape(copy['footer'])}</td></tr></table></td></tr></table></div></body></html>"""
    subject = "Iranian Emerald | کد تأیید شما" if loc == "fa" else OTP_SUBJECT
    return subject, plain, html

COPY = {
    "en": {
        "subject": "Iranian Emerald | Reset your password",
        "greeting_named": "Hello {name},",
        "greeting": "Hello,",
        "intro": "We received a request to reset your Iranian Emerald password.",
        "cta": "Reset Password",
        "expiry": "This link will expire after 2 hours.",
        "ignore": "If you did not request a password reset, you can safely ignore this email.",
        "fallback": "If the button does not work, copy and paste this address into your browser:",
        "sign_off": "Iranian Emerald",
        "automated": "This is an automated account-security email sent because a password reset was requested for this address.",
    },
    "fa": {
        "subject": "Iranian Emerald | بازیابی رمز عبور",
        "greeting_named": "سلام {name}،",
        "greeting": "سلام،",
        "intro": "درخواست بازیابی رمز عبور حساب کاربری شما دریافت شده است.",
        "cta": "بازیابی رمز عبور",
        "expiry": "این لینک تا ۲ ساعت معتبر است.",
        "ignore": "اگر شما این درخواست را ارسال نکرده‌اید، می‌توانید این ایمیل را نادیده بگیرید.",
        "fallback": "اگر دکمه کار نکرد، این نشانی را در مرورگر وارد کنید:",
        "sign_off": "Iranian Emerald",
        "automated": "این یک ایمیل خودکار امنیت حساب است که به دلیل درخواست بازیابی رمز عبور برای این نشانی ارسال شده است.",
    },
    "ar": {
        "subject": "Iranian Emerald | إعادة تعيين كلمة المرور",
        "greeting_named": "مرحباً {name}،",
        "greeting": "مرحباً،",
        "intro": "تلقّينا طلباً لإعادة تعيين كلمة مرور حسابك في Iranian Emerald.",
        "cta": "إعادة تعيين كلمة المرور",
        "expiry": "تنتهي صلاحية هذا الرابط بعد ساعتين.",
        "ignore": "إذا لم تطلب إعادة التعيين فيمكنك تجاهل هذه الرسالة بأمان.",
        "fallback": "إذا لم يعمل الزر فانسخ هذا العنوان إلى المتصفح:",
        "sign_off": "Iranian Emerald",
        "automated": "هذه رسالة أمنية تلقائية أُرسلت لأن طلباً لإعادة تعيين كلمة المرور ورد من هذا العنوان.",
    },
    "tr": {
        "subject": "Iranian Emerald | Şifrenizi sıfırlayın",
        "greeting_named": "Merhaba {name},",
        "greeting": "Merhaba,",
        "intro": "Iranian Emerald hesabınız için bir şifre sıfırlama isteği aldık.",
        "cta": "Şifreyi sıfırla",
        "expiry": "Bu bağlantı 2 saat sonra sona erer.",
        "ignore": "Bu isteği siz göndermediyseniz bu e-postayı yok sayabilirsiniz.",
        "fallback": "Düğme çalışmazsa bu adresi tarayıcınıza yapıştırın:",
        "sign_off": "Iranian Emerald",
        "automated": "Bu e-posta, bu adres için şifre sıfırlama istendiği için gönderilen otomatik bir hesap güvenliği iletisidir.",
    },
}


def normalize_locale(locale: str | None) -> str:
    code = (locale or "en").split("-")[0].lower()
    return code if code in COPY else "en"


def render_password_reset(
    reset_url: str,
    locale: str | None,
    user_name: str | None = None,
    brand_name: str | None = None,
) -> tuple[str, str, str]:
    loc = normalize_locale(locale)
    copy = COPY[loc]
    brand = (brand_name or copy["sign_off"]).strip()
    rtl = loc in {"fa", "ar"}
    direction = "rtl" if rtl else "ltr"
    align = "right" if rtl else "left"
    safe_url = escape(reset_url, quote=True)
    name = (user_name or "").strip()
    safe_greeting = escape(copy["greeting_named"].format(name=name)) if name else escape(copy["greeting"])

    html = f"""<!doctype html>
<html lang="{loc}" dir="{direction}">
<head><meta charset="utf-8"><title>{escape(copy['cta'])}</title></head>
<body style="margin:0;background:#fbfaf6;color:#2c241e;font-family:Tahoma,Arial,sans-serif;">
  <div style="max-width:560px;margin:24px auto;background:#fffdf8;border:1px solid #eadfd0;border-radius:16px;padding:28px;text-align:{align};">
    <p style="margin:0 0 8px;color:#c4a574;letter-spacing:.12em;font-size:12px;">{escape(brand.upper())}</p>
    <p style="line-height:1.7;margin:0 0 12px;font-size:15px;">{safe_greeting}</p>
    <p style="line-height:1.7;margin:0 0 20px;">{escape(copy["intro"])}</p>
    <p style="margin:0 0 24px;">
      <a href="{safe_url}" style="display:inline-block;background:#6e3a42;color:#fffdf8;text-decoration:none;padding:12px 22px;border-radius:999px;font-size:14px;">{escape(copy["cta"])}</a>
    </p>
    <p style="line-height:1.7;margin:0 0 12px;color:#8a7666;font-size:14px;">{escape(copy["expiry"])}</p>
    <p style="line-height:1.7;margin:0 0 16px;font-size:14px;">{escape(copy["ignore"])}</p>
    <p style="line-height:1.7;margin:0 0 16px;color:#8a7666;font-size:12px;">{escape(copy["fallback"])}<br>
      <span style="word-break:break-all;">{safe_url}</span>
    </p>
    <p style="line-height:1.7;margin:0 0 12px;font-size:14px;">{escape(brand)}</p>
    <p style="line-height:1.6;margin:0;color:#8a7666;font-size:12px;border-top:1px solid #eadfd0;padding-top:14px;">{escape(copy['automated'])}</p>
  </div>
</body>
</html>"""
    plain_greeting = copy["greeting_named"].format(name=name) if name else copy["greeting"]
    text = (
        f"{plain_greeting}\n\n"
        f"{copy['intro']}\n\n"
        f"{copy['cta']}: {reset_url}\n\n"
        f"{copy['expiry']}\n"
        f"{copy['ignore']}\n\n"
        f"{copy['automated']}\n\n"
        f"{brand}\n"
    )
    return copy["subject"], text, html
