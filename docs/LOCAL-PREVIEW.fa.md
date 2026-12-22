# پیش‌نمایش محلی و تست گوشی

این نسخه از پایگاه داده و Volumeهای پروژه اصلی استفاده نمی‌کند. Compose اصلی دست‌نخورده می‌ماند. روی هیچ روتر Port Forwarding ایجاد نشده است.

## اجرای مجدد بدون از دست‌دادن تنظیم ایمیل/شبکه

**مرجع فعلی HTTPS و دو شماره QA:** `VOICE-TEST.fa.md` و `CONTINUE-ON-NEW-PC.fa.md`. برای حفظ تمام overrideها از `./scripts/start-local-preview.ps1` استفاده کنید؛ دستور HTTP پایین سابقه مرحله قبلی است و تماس گوشی را پیکربندی نمی‌کند. تماس HTTPS محلی بعداً توسط مالک روی گوشی/کامپیوتر در هر دو جهت تأیید شد.

فایل ignoreشده `.env.preview.local` فقط گیرنده‌های صریح ایمیل واقعی و IP وای‌فای کامپیوتر را دارد. اسرار SMTP از همان `.env` قبلی خوانده می‌شوند. مقدار آن‌ها را در Git، گزارش یا خروجی `docker compose config` منتشر نکنید.

```powershell
docker compose --env-file .env --env-file .env.preview.local -f docker-compose.qa.yml -f docker-compose.preview-email.yml -f docker-compose.lan.yml up -d --no-deps api web
```

- `EMAIL_PREVIEW_REAL_RECIPIENTS`: فهرست ایمیل‌های صاحبانی که ارسال واقعی را صریحاً درخواست کرده‌اند؛ بدون wildcard. سایر گیرنده‌های QA فقط در Mailpit ذخیره می‌شوند. این مسیر فقط در APP_ENV=test اعمال می‌شود و EMAIL_ENABLED=false را دور نمی‌زند.
- `PREVIEW_LAN_HOST`: IPv4 وای‌فای فعلی کامپیوتر. در صورت تغییر DHCP آن را در فایل محلی اصلاح و فرمان بالا را تکرار کنید.
- گوشی و کامپیوتر روی همان Wi-Fi باشند؛ نشانی `http://<PREVIEW_LAN_HOST>:13021` را باز کنید. API روی همان IP و پورت 18021 است. در این حالت روی کامپیوتر هم استفاده از همین نشانی LAN ترجیح دارد تا Cookie و API یک میزبان داشته باشند.
- DB، Redis، Mailpit و مدل AI برای شبکه Wi-Fi منتشر نمی‌شوند.
- دسترسی از IP خود کامپیوتر با پاسخ 200 وب/API آزموده شد؛ این نتیجه جای تست از دستگاه فیزیکی را نمی‌گیرد. افزودن Rule محدود Windows Firewall با حساب فعلی Access denied داشت. اگر گوشی به صفحه نرسید، Administrator باید فقط TCP 13021/18021 را برای LocalSubnet و IP همین کامپیوتر مجاز کند؛ فایروال را به‌طور کلی خاموش نکنید.
- HTTP محلی برای بررسی فروشگاه، فرم و ورود مناسب است؛ میکروفون موبایل به Secure Context/HTTPS نیاز دارد. تماس واقعی موبایل و NAT/TURN با این URL تأیید نشده‌اند.

برای بازگشت به تست کاملاً محلی، بدون تغییر داده‌ها، فقط فایل‌های override را در اجرای بعدی حذف کنید:

```powershell
docker compose -f docker-compose.qa.yml up -d --no-deps api web
```

در این حالت ایمیل‌ها دوباره به صندوق QA می‌روند و پورت‌ها فقط loopback هستند. این دستور را هنگام تست فعال کاربر اجرا نکنید؛ ارسال واقعی و دسترسی گوشی را قطع می‌کند. هیچ `down -v` یا حذف Volume مجاز نیست.
