from __future__ import annotations

from html import escape

COPY = {
    "en": {
        "subject": "Reset your Sweet Baklava password",
        "greeting_named": "Hello {name},",
        "greeting": "Hello,",
        "intro": "We received a request to reset your Sweet Baklava password.",
        "cta": "Reset Password",
        "expiry": "This link will expire after 2 hours.",
        "ignore": "If you did not request a password reset, you can safely ignore this email.",
        "fallback": "If the button does not work, copy and paste this address into your browser:",
        "sign_off": "Sweet Baklava Shop",
    },
    "fa": {
        "subject": "بازیابی رمز عبور فروشگاه باقلوا",
        "greeting_named": "سلام {name}،",
        "greeting": "سلام،",
        "intro": "درخواست بازیابی رمز عبور حساب کاربری شما دریافت شده است.",
        "cta": "بازیابی رمز عبور",
        "expiry": "این لینک تا ۲ ساعت معتبر است.",
        "ignore": "اگر شما این درخواست را ارسال نکرده‌اید، می‌توانید این ایمیل را نادیده بگیرید.",
        "fallback": "اگر دکمه کار نکرد، این نشانی را در مرورگر وارد کنید:",
        "sign_off": "Sweet Baklava Shop",
    },
    "ar": {
        "subject": "إعادة تعيين كلمة مرور Sweet Baklava",
        "greeting_named": "مرحباً {name}،",
        "greeting": "مرحباً،",
        "intro": "تلقّينا طلباً لإعادة تعيين كلمة مرور حسابك في Sweet Baklava.",
        "cta": "إعادة تعيين كلمة المرور",
        "expiry": "تنتهي صلاحية هذا الرابط بعد ساعتين.",
        "ignore": "إذا لم تطلب إعادة التعيين فيمكنك تجاهل هذه الرسالة بأمان.",
        "fallback": "إذا لم يعمل الزر فانسخ هذا العنوان إلى المتصفح:",
        "sign_off": "Sweet Baklava Shop",
    },
    "tr": {
        "subject": "Sweet Baklava şifrenizi sıfırlayın",
        "greeting_named": "Merhaba {name},",
        "greeting": "Merhaba,",
        "intro": "Sweet Baklava hesabınız için bir şifre sıfırlama isteği aldık.",
        "cta": "Şifreyi sıfırla",
        "expiry": "Bu bağlantı 2 saat sonra sona erer.",
        "ignore": "Bu isteği siz göndermediyseniz bu e-postayı yok sayabilirsiniz.",
        "fallback": "Düğme çalışmazsa bu adresi tarayıcınıza yapıştırın:",
        "sign_off": "Sweet Baklava Shop",
    },
}


def normalize_locale(locale: str | None) -> str:
    code = (locale or "fa").split("-")[0].lower()
    return code if code in COPY else "fa"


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
    <p style="line-height:1.7;margin:0;font-size:14px;">{escape(brand)}</p>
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
        f"{brand}\n"
    )
    return copy["subject"], text, html
