from app.notifications.templates import OTP_SUBJECT, render_otp_email


def test_english_otp_email_is_branded_and_dynamic():
    subject, text, html = render_otp_email("094175", "en", 10)
    assert subject == "Iranian Emerald | Your verification code" == OTP_SUBJECT
    assert "094175" in text and "094175" in html
    assert "10 minutes" in text
    assert 'dir="ltr"' in html
    assert "Negin Sabz Iran" not in html + text
    assert "Damghan Baklava" not in html + text


def test_persian_otp_email_uses_rtl_and_plain_text_fallback():
    subject, text, html = render_otp_email("381204", "fa", 10)
    assert subject == "Iranian Emerald | کد تأیید شما"
    assert "381204" in text and "381204" in html
    assert "۱۰" not in text  # expiry stays dynamic and machine-readable
    assert "10 دقیقه" in text
    assert 'lang="fa" dir="rtl"' in html
    assert "تأیید هویت" in html
