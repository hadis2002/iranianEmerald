from datetime import datetime, timezone

UTC = timezone.utc
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import (
    Article,
    ArticleCategory,
    FAQ,
    HomepageSection,
    Packaging,
    Page,
    Price,
    PriceHistory,
    Product,
    ShippingMethod,
    SiteSetting,
    User,
    UserRole,
)
from app.security import hash_password
from app.utils.helpers import dumps


I18N = dict[str, str]


def t(fa: str, en: str, ar: str, tr: str) -> I18N:
    return {"fa": fa, "en": en, "ar": ar, "tr": tr}


async def seed_if_empty(db: AsyncSession) -> None:
    existing = await db.scalar(select(User).where(User.email == settings.seed_admin_email))
    if existing:
        return

    admin = User(
        email=settings.seed_admin_email.lower(),
        password_hash=hash_password(settings.seed_admin_password),
        auth_provider="password",
        first_name="Maison",
        last_name="Damghan",
        role=UserRole.ADMIN.value,
        is_active=True,
        is_email_verified=True,
        locale="fa",
    )
    customer = User(
        email=settings.seed_customer_email.lower(),
        password_hash=hash_password(settings.seed_customer_password),
        auth_provider="password",
        first_name="Leila",
        last_name="Karimi",
        role=UserRole.CUSTOMER.value,
        is_active=True,
        is_email_verified=True,
        locale="fa",
    )
    db.add_all([admin, customer])

    product = Product(
        slug="damghan-baklava",
        sku="DMG-BKL-001",
        name_json=dumps(t("باقلوا دامغانی", "Damghan Baklava", "بقلاوة دامغان", "Damghan Baklavası")),
        description_json=dumps(
            t(
                "باقلوای دامغانی با خمیر یوفکا، پودر پسته دامغان، بادام، کره، گلاب، هل و زعفران.",
                "Layered Damghan baklava with yufka, pistachio, almond, butter, rosewater, cardamom and saffron.",
                "بقلاوة دامغان بطبقات اليوفكا والفستق واللوز والزبدة وماء الورد والهيل والزعفران.",
                "Yufka, Damghan fıstığı, badem, tereyağı, gül suyu, kakule ve safran ile katmanlı baklava.",
            )
        ),
        story_json=dumps(
            t(
                "دامغان، شهر پسته و باغ‌های کهن، الهام‌بخش این باقلوا است. هر لایه با دقت و آرامش شکل می‌گیرد.",
                "Damghan, a city of pistachio groves and ancient gardens, inspires this baklava. Each layer is shaped with patience.",
                "دامغان، مدينة الفستق والحدائق العريقة، تُلهم هذه البقلاوة. تُشكَّل كل طبقة بصبر.",
                "Fıstık bahçeleriyle tanınan Damghan bu baklavaya ilham verir. Her kat sabırla şekillenir.",
            )
        ),
        ingredients_json=dumps(
            [
                {"key": "yufka", "name": t("خمیر یوفکا", "Layered dough / Yufka", "عجين اليوفكا", "Yufka hamuru")},
                {"key": "pistachio", "name": t("پودر پسته دامغان", "Damghan pistachio powder", "مسحوق فستق دامغان", "Damghan fıstık tozu")},
                {"key": "almond", "name": t("پودر بادام", "Almond powder", "مسحوق اللوز", "Badem tozu")},
                {"key": "butter", "name": t("کره", "Butter", "زبدة", "Tereyağı")},
                {"key": "sugar", "name": t("شکر", "Sugar", "سكر", "Şeker")},
                {"key": "rosewater", "name": t("گلاب", "Rosewater", "ماء الورد", "Gül suyu")},
                {"key": "cardamom", "name": t("هل", "Cardamom", "هيل", "Kakule")},
                {"key": "saffron", "name": t("زعفران", "Saffron", "زعفران", "Safran")},
            ]
        ),
        features_json=dumps(
            [
                t("برش‌های لوزی", "Diamond-shaped cuts", "قطع على شكل معين", "Baklava dilimleri"),
                t("تنوع پسته و بادام", "Pistachio and almond varieties", "أصناف الفستق واللوز", "Fıstık ve badem çeşitleri"),
                t("بافت لایه‌لایه و ترد", "Crispy layered texture", "قوام مقرمش متعدد الطبقات", "Çıtır katmanlı doku"),
            ]
        ),
        images_json=dumps(
            [
                "/images/product/baklava-hero.jpg",
                "/images/product/baklava-detail.jpg",
                "/images/product/baklava-cut.jpg",
                "/images/product/baklava-box.jpg",
            ]
        ),
        is_active=True,
    )
    db.add(product)
    await db.flush()

    now = datetime.now(UTC)
    db.add(
        Price(
            product_id=product.id,
            amount=Decimal("1800000"),
            currency="IRR",
            channel="retail",
            effective_from=now,
            status="active",
            is_authoritative=True,
            note="Launch retail price per kilogram",
        )
    )
    db.add(
        PriceHistory(
            product_id=product.id,
            amount=Decimal("1800000"),
            currency="IRR",
            channel="retail",
            effective_from=now,
            note="Initial price",
        )
    )

    packs = [
        Packaging(
            code="economic",
            title_json=dumps(t("اقتصادی", "Economic", "اقتصادي", "Ekonomik")),
            description_json=dumps(t("بسته‌بندی روزمره و سبک", "Everyday lightweight packaging", "تغليف يومي خفيف", "Günlük hafif ambalaj")),
            material_json=dumps(t("جعبه مقوایی", "Cardboard box", "علبة كرتون", "Karton kutu")),
            min_weight_g=250,
            max_weight_g=5000,
            min_qty=1,
            max_qty=20,
            allowed_channels_json=dumps(["retail", "wholesale"]),
            extra_price=Decimal("0"),
            sort_order=1,
        ),
        Packaging(
            code="nowruz",
            title_json=dumps(t("نوروز", "Nowruz", "النوروز", "Nevruz")),
            description_json=dumps(t("هدیه نوروزی تا ۲ کیلو", "Festive Nowruz gift, up to 2kg", "هدية النوروز حتى ٢ كغ", "Nevruz hediyesi, 2 kg'ye kadar")),
            material_json=dumps(t("جعبه جشن با روبان", "Festive box with ribbon", "علبة احتفالية مع شريط", "Kurdeleli kutlama kutusu")),
            min_weight_g=250,
            max_weight_g=2000,
            min_qty=1,
            max_qty=8,
            allowed_channels_json=dumps(["retail"]),
            extra_price=Decimal("120000"),
            sort_order=2,
        ),
        Packaging(
            code="organizational",
            title_json=dumps(t("سازمانی", "Organizational", "مؤسسي", "Kurumsal")),
            description_json=dumps(t("مناسب سفارش‌های شرکتی", "Designed for corporate gifting", "مناسب للهدايا المؤسسية", "Kurumsal hediyeler için")),
            material_json=dumps(t("جعبه شرکتی", "Corporate box", "علبة شركات", "Kurumsal kutu")),
            min_weight_g=500,
            max_weight_g=10000,
            min_qty=1,
            max_qty=40,
            allowed_channels_json=dumps(["retail", "wholesale"]),
            extra_price=Decimal("180000"),
            sort_order=3,
        ),
        Packaging(
            code="gift",
            title_json=dumps(t("هدیه", "Gift", "هدية", "Hediye")),
            description_json=dumps(t("بسته‌بندی لوکس برای هدیه", "Luxury gift presentation", "تقديم فاخر للهدايا", "Lüks hediye sunumu")),
            material_json=dumps(t("جعبه سخت با آستر پارچه‌ای", "Rigid box with fabric lining", "علبة صلبة ببطانة قماش", "Kumaş astarlı kutu")),
            min_weight_g=250,
            max_weight_g=3000,
            min_qty=1,
            max_qty=12,
            allowed_channels_json=dumps(["retail"]),
            extra_price=Decimal("250000"),
            sort_order=4,
        ),
        Packaging(
            code="luxury",
            title_json=dumps(t("لوکس", "Luxury", "فاخر", "Lüks")),
            description_json=dumps(t("کلکسیون ویژه نگین سبز ایران", "Negin Sabz Iran collection packaging", "تغليف مجموعة نگین سبز ایران الخاصة", "Negin Sabz Iran koleksiyon ambalajı")),
            material_json=dumps(t("جعبه سخت و مهر ووم", "Rigid box with wax seal", "علبة صلبة مع ختم شمعي", "Mühürlü sert kutu")),
            min_weight_g=500,
            max_weight_g=4000,
            min_qty=1,
            max_qty=6,
            allowed_channels_json=dumps(["retail", "wholesale"]),
            extra_price=Decimal("420000"),
            sort_order=5,
        ),
        Packaging(
            code="export",
            title_json=dumps(t("صادراتی", "Export", "تصدير", "İhracat")),
            description_json=dumps(t("بسته‌بندی صادراتی ۱ تا ۲۵ کیلو", "Export-ready packaging, 1–25kg", "تغليف تصدير من ١ إلى ٢٥ كغ", "İhracat ambalajı, 1–25 kg")),
            material_json=dumps(t("جعبه صادراتی با محافظ رطوبت", "Export carton with moisture barrier", "كرتون تصدير بحاجز رطوبة", "Neme dayanıklı ihracat kartonu")),
            min_weight_g=1000,
            max_weight_g=25000,
            min_qty=1,
            max_qty=40,
            allowed_channels_json=dumps(["export", "wholesale_foreign", "retail_foreign"]),
            extra_price=Decimal("0"),
            sort_order=6,
        ),
        Packaging(
            code="bulk",
            title_json=dumps(t("فله", "Bulk", "بالجملة", "Dökme")),
            description_json=dumps(t("سفارش عمده ۵ تا ۳۰ کیلو", "Bulk orders, 5–30kg", "طلبات الجملة من ٥ إلى ٣٠ كغ", "Toplu sipariş, 5–30 kg")),
            material_json=dumps(t("کارتن صنعتی", "Industrial carton", "كرتون صناعي", "Endüstriyel karton")),
            min_weight_g=5000,
            max_weight_g=30000,
            min_qty=1,
            max_qty=20,
            allowed_channels_json=dumps(["wholesale"]),
            extra_price=Decimal("0"),
            sort_order=7,
        ),
    ]
    db.add_all(packs)

    db.add_all(
        [
            ShippingMethod(
                code="tehran-express",
                title_json=dumps(t("ارسال سریع تهران", "Tehran express", "توصيل طهران السريع", "Tahran ekspres")),
                description_json=dumps(t("۱ تا ۲ روز کاری", "1–2 business days", "١–٢ يوم عمل", "1–2 iş günü")),
                channel="retail",
                base_cost=Decimal("85000"),
                per_kg_cost=Decimal("25000"),
                currency="IRR",
                countries_json=dumps(["IR"]),
                min_days=1,
                max_days=2,
            ),
            ShippingMethod(
                code="iran-standard",
                title_json=dumps(t("ارسال سراسری ایران", "Iran nationwide", "الشحن داخل إيران", "İran genel kargo")),
                description_json=dumps(t("۲ تا ۵ روز کاری", "2–5 business days", "٢–٥ أيام عمل", "2–5 iş günü")),
                channel="retail",
                base_cost=Decimal("120000"),
                per_kg_cost=Decimal("35000"),
                currency="IRR",
                countries_json=dumps(["IR"]),
                min_days=2,
                max_days=5,
            ),
            ShippingMethod(
                code="wholesale-freight",
                title_json=dumps(t("باربری عمده", "Wholesale freight", "شحن الجملة", "Toptan nakliye")),
                channel="wholesale",
                base_cost=Decimal("0"),
                per_kg_cost=Decimal("0"),
                currency="IRR",
                countries_json=dumps(["IR", "*"]),
                min_days=3,
                max_days=10,
            ),
            ShippingMethod(
                code="export-air",
                title_json=dumps(t("هوایی صادراتی", "Export air freight", "الشحن الجوي للتصدير", "İhracat hava kargo")),
                channel="export",
                base_cost=Decimal("0"),
                per_kg_cost=Decimal("0"),
                currency="USD",
                countries_json=dumps(["*"]),
                min_days=5,
                max_days=14,
            ),
        ]
    )

    faqs = [
        (
            "orders",
            t("چگونه سفارش ثبت کنم؟", "How do I place an order?", "كيف أقدّم طلباً؟", "Nasıl sipariş veririm?"),
            t(
                "محصول را انتخاب کنید، وزن و بسته‌بندی را مشخص کنید و از سبد خرید به پرداخت زیبال بروید.",
                "Choose the product, select weight and packaging, then continue from the cart to Zibal checkout.",
                "اختر المنتج والوزن والتغليف ثم تابع من السلة إلى بوابة زيبال.",
                "Ürünü seçin, gramaj ve ambalajı belirleyin, sepetten Zibal ödemesine geçin.",
            ),
            ["order", "buy", "checkout", "سفارش", "خرید"],
        ),
        (
            "payment",
            t("چه روش پرداختی دارید؟", "Which payment methods do you accept?", "ما طرق الدفع المعتمدة؟", "Hangi ödeme yöntemlerini kabul ediyorsunuz?"),
            t(
                "پرداخت آنلاین از طریق درگاه زیبال انجام می‌شود. مبلغ در سرور بررسی و تأیید می‌گردد.",
                "Online payment is processed through Zibal. The amount is verified on the server.",
                "يتم الدفع عبر بوابة زيبال ويتم التحقق من المبلغ على الخادم.",
                "Ödeme Zibal üzerinden alınır ve tutar sunucuda doğrulanır.",
            ),
            ["payment", "zibal", "پرداخت", "زیبال"],
        ),
        (
            "shipping",
            t("ارسال به کجا انجام می‌شود؟", "Where do you ship?", "إلى أين يتم الشحن؟", "Nereye kargo yapıyorsunuz?"),
            t(
                "ارسال خرده‌فروشی در ایران انجام می‌شود. سفارش‌های عمده و صادرات مسیر جداگانه و پیش‌فاکتور دارند.",
                "Retail shipping is available across Iran. Wholesale and export follow a quotation workflow.",
                "الشحن بالتجزئة داخل إيران. الجملة والتصدير يتمان عبر عرض السعر.",
                "Perakende kargo İran içindir. Toptan ve ihracat teklif süreciyle ilerler.",
            ),
            ["shipping", "delivery", "ارسال", "ارسال سفارش"],
        ),
        (
            "wholesale",
            t("خرید عمده چگونه است؟", "How does wholesale work?", "كيف تعمل مبيعات الجملة؟", "Toptan satış nasıl işler?"),
            t(
                "عمده‌فروشی تسویه مستقیم ندارد. درخواست قیمت بدهید، پیش‌فاکتور دریافت کنید و پس از تأیید به سفارش تبدیل شود.",
                "Wholesale is not direct checkout. Submit an RFQ, review the quote, then accept to create an order.",
                "الجملة ليست دفعاً مباشراً. أرسل طلب تسعير ثم اقبل العرض ليتحول إلى طلب.",
                "Toptan doğrudan ödeme değildir. Teklif isteyin, onaylayın, siparişe dönüşsün.",
            ),
            ["wholesale", "b2b", "عمده", "عمده فروشی"],
        ),
        (
            "export",
            t("صادرات چگونه انجام می‌شود؟", "How does export work?", "كيف يتم التصدير؟", "İhracat nasıl yapılır?"),
            t(
                "از صفحه صادرات درخواست قیمت ثبت کنید. تیم ما بسته‌بندی، مدارک و لجستیک را بررسی و پیش‌فاکتور صادراتی ارسال می‌کند.",
                "Submit an export pricing request. Our team reviews packaging, documents and logistics, then issues an export quote.",
                "قدّم طلب تسعير تصدير. نراجع التغليف والمستندات والخدمات اللوجستية ثم نرسل عرضاً.",
                "İhracat teklif talebi gönderin. Ambalaj, evrak ve lojistik incelenerek teklif hazırlanır.",
            ),
            ["export", "international", "صادرات"],
        ),
        (
            "tracking",
            t("چگونه سفارشم را پیگیری کنم؟", "How do I track my order?", "كيف أتتبع طلبي؟", "Siparişimi nasıl takip ederim?"),
            t(
                "پس از پرداخت، شماره سفارش و رمز پیگیری در صفحه تأیید نمایش داده می‌شود. هر دو را در صفحه پیگیری سفارش وارد کنید. مشتریان واردشده می‌توانند از سفارش‌های من هم ببینند.",
                "After payment, the confirmation page shows your order number and tracking token. Enter both on Track order. Signed-in customers can also use My Orders.",
                "بعد الدفع تظهر صفحة التأكيد رقم الطلب ورمز التتبع. أدخلهما في صفحة التتبع. العملاء المسجلون يمكنهم أيضاً فتح طلباتي.",
                "Ödeme sonrası onay sayfası sipariş no ve takip kodunu gösterir. İkisini de takip sayfasına girin. Üyeler Siparişlerim’den de bakabilir.",
            ),
            ["track", "tracking", "پیگیری"],
        ),
    ]
    for idx, (cat, q, a, keys) in enumerate(faqs):
        db.add(FAQ(category=cat, question_json=dumps(q), answer_json=dumps(a), keywords_json=dumps(keys), sort_order=idx))

    heritage = ArticleCategory(slug="heritage", title_json=dumps(t("میراث", "Heritage", "تراث", "Miras")))
    craft = ArticleCategory(slug="craft", title_json=dumps(t("ساخت", "Craft", "حرفة", "Zanaat")))
    db.add_all([heritage, craft])
    await db.flush()

    db.add_all(
        [
            Article(
                slug="damghan-pistachio-gardens",
                category_id=heritage.id,
                title_json=dumps(t("باغ‌های پسته دامغان", "The pistachio gardens of Damghan", "بساتين فستق دامغان", "Damghan fıstık bahçeleri")),
                excerpt_json=dumps(t("جایی که عطر پسته با خاک کویر آمیخته می‌شود.", "Where pistachio fragrance meets desert earth.", "حيث يلتقي عبق الفستق بأرض الصحراء.", "Fıstık kokusunun çöl toprağıyla buluştuğu yer.")),
                body_json=dumps(
                    t(
                        "دامغان در حاشیه کویر، قرن‌هاست پسته می‌کارد. این میوه، ستون طعم باقلوای ماست.",
                        "On the edge of the desert, Damghan has grown pistachios for centuries. That nut is the backbone of our baklava.",
                        "على أطراف الصحراء تزرع دامغان الفستق منذ قرون. هذا هو عماد بقلاوتنا.",
                        "Çölün kenarında Damghan yüzyıllardır fıstık yetiştirir. Baklavamızın omurgası bu lezzettir.",
                    )
                ),
                cover_image="/images/articles/pistachio-gardens.jpg",
                is_published=True,
                published_at=now,
            ),
            Article(
                slug="layers-of-yufka",
                category_id=craft.id,
                title_json=dumps(t("لایه‌های یوفکا", "Layers of yufka", "طبقات اليوفكا", "Yufka katmanları")),
                excerpt_json=dumps(t("ترد بودن از صبر می‌آید.", "Crispness comes from patience.", "القرمشة تأتي من الصبر.", "Çıtırlık sabırdan gelir.")),
                body_json=dumps(
                    t(
                        "هر لایه باید نازک، یکدست و آرام باشد تا در دهان بشکند نه خرد شود.",
                        "Each sheet must be thin, even and calm so it shatters gently rather than crumbling.",
                        "يجب أن تكون كل طبقة رقيقة ومنتظمة لتتفتت برقة.",
                        "Her yufka ince ve dengeli olmalı; ağızda dağılmalı, ufalanmamalı.",
                    )
                ),
                cover_image="/images/articles/yufka.jpg",
                is_published=True,
                published_at=now,
            ),
            Article(
                slug="gifting-nowruz",
                category_id=heritage.id,
                title_json=dumps(t("هدیه نوروز", "Gifting for Nowruz", "هدايا النوروز", "Nevruz hediyesi")),
                excerpt_json=dumps(t("شیرینی به‌عنوان زبان احترام.", "Sweets as a language of respect.", "الحلويات كلغة للاحترام.", "Tatlı, bir saygı dilidir.")),
                body_json=dumps(
                    t(
                        "در نوروز، باقلوا فقط خوراک نیست؛ نشانه میهمان‌نوازی و شروع تازه است.",
                        "At Nowruz, baklava is hospitality made edible; a gesture of renewal.",
                        "في النوروز ليست البقلاوة طعاماً فقط، بل كرم وضيافة.",
                        "Nevruz'da baklava yalnızca tatlı değil, bir konukseverlik jestidir.",
                    )
                ),
                cover_image="/images/articles/nowruz.jpg",
                is_published=True,
                published_at=now,
            ),
        ]
    )

    db.add_all(
        [
            Page(
                slug="about",
                title_json=dumps(t("درباره ما", "About us", "من نحن", "Hakkımızda")),
                body_json=dumps(
                    t(
                        "نگین سبز ایران یک برند شیرینی ایرانی است که باقلوای دامغانی را برای جهان می‌پزد؛ با دقت، اصالت و استاندارد صادرات.",
                        "Negin Sabz Iran is an Iranian confectionery brand baking Damghan baklava for the world with care, origin and export discipline.",
                        "نگین سبز ایران علامة حلويات إيرانية تخبز بقلاوة دامغان للعالم بعناية وأصل ومعايير تصدير.",
                        "Negin Sabz Iran, Damghan baklavasını özen, köken ve ihracat disipliniyle dünyaya sunar.",
                    )
                ),
                seo_json=dumps({"title": t("درباره نگین سبز ایران", "About Negin Sabz Iran", "عن نگین سبز ایران", "Negin Sabz Iran hakkında")}),
            ),
            Page(
                slug="contact",
                title_json=dumps(t("تماس", "Contact", "تواصل", "İletişim")),
                body_json=dumps(t("برای خرده‌فروشی، عمده و صادرات با ما در ارتباط باشید.", "Reach us for retail, wholesale and export.", "تواصل معنا للتجزئة والجملة والتصدير.", "Perakende, toptan ve ihracat için bize ulaşın.")),
                seo_json=dumps({}),
            ),
        ]
    )

    db.add(
        HomepageSection(
            key="hero",
            content_json=dumps(
                {
                    "kicker": t("شیرینی اصیل ایرانی", "A Taste of Authentic Iran", "حلوى إيرانية أصيلة", "Otantik İran'ın tadı"),
                    "title": t("باقلوا دامغانی", "Damghan Baklava", "بقلاوة دامغان", "Damghan Baklavası"),
                    "subtitle": t(
                        "پسته دامغان، بادام، گلاب و زعفران؛ لایه‌هایی که با آرامش پخته می‌شوند.",
                        "Damghan pistachio, almond, rosewater and saffron, baked in patient layers.",
                        "فستق دامغان واللوز وماء الورد والزعفران، تُخبز بطبقات صبورة.",
                        "Damghan fıstığı, badem, gül suyu ve safran; sabırlı katmanlarla pişer.",
                    ),
                }
            ),
            images_json=dumps(["/images/home/hero.jpg"]),
            sort_order=1,
        )
    )
    db.add(SiteSetting(key="brand", value_json=dumps({"name": "Negin Sabz Iran", "product": "Damghan Baklava"})))
    await db.commit()


async def refresh_brand_content(db: AsyncSession) -> None:
    """Update seeded CMS copy when the official brand name changes (idempotent)."""
    brand = await db.scalar(select(SiteSetting).where(SiteSetting.key == "brand"))
    if brand:
        from app.utils.helpers import dumps, loads

        data = loads(brand.value_json, {})
        if data.get("name") in {"Maison Damghan", "خانه دامغان", "ميزون دامغان"}:
            data["name"] = "Negin Sabz Iran"
            brand.value_json = dumps(data)

    about = await db.scalar(select(Page).where(Page.slug == "about"))
    if about and ("خانه دامغان" in (about.body_json or "") or "Maison Damghan" in (about.body_json or "")):
        about.body_json = dumps(
            t(
                "نگین سبز ایران یک برند شیرینی ایرانی است که باقلوای دامغانی را برای جهان می‌پزد؛ با دقت، اصالت و استاندارد صادرات.",
                "Negin Sabz Iran is an Iranian confectionery brand baking Damghan baklava for the world with care, origin and export discipline.",
                "نگین سبز ایران علامة حلويات إيرانية تخبز بقلاوة دامغان للعالم بعناية وأصل ومعايير تصدير.",
                "Negin Sabz Iran, Damghan baklavasını özen, köken ve ihracat disipliniyle dünyaya sunar.",
            )
        )
        about.seo_json = dumps({"title": t("درباره نگین سبز ایران", "About Negin Sabz Iran", "عن نگین سبز ایران", "Negin Sabz Iran hakkında")})

    luxury = await db.scalar(select(Packaging).where(Packaging.code == "luxury"))
    if luxury and ("خانه دامغان" in (luxury.description_json or "") or "Maison Damghan" in (luxury.description_json or "")):
        luxury.description_json = dumps(
            t(
                "کلکسیون ویژه نگین سبز ایران",
                "Negin Sabz Iran collection packaging",
                "تغليف مجموعة نگین سبز ایران الخاصة",
                "Negin Sabz Iran koleksiyon ambalajı",
            )
        )

    await db.commit()


async def refresh_tracking_faq(db: AsyncSession) -> None:
    item = await db.scalar(select(FAQ).where(FAQ.category == "tracking"))
    if not item:
        return
    item.answer_json = dumps(
        t(
            "پس از پرداخت، شماره سفارش و رمز پیگیری در صفحه تأیید نمایش داده می‌شود. هر دو را در صفحه پیگیری سفارش وارد کنید. مشتریان واردشده می‌توانند از سفارش‌های من هم ببینند.",
            "After payment, the confirmation page shows your order number and tracking token. Enter both on Track order. Signed-in customers can also use My Orders.",
            "بعد الدفع تظهر صفحة التأكيد رقم الطلب ورمز التتبع. أدخلهما في صفحة التتبع. العملاء المسجلون يمكنهم أيضاً فتح طلباتي.",
            "Ödeme sonrası onay sayfası sipariş no ve takip kodunu gösterir. İkisini de takip sayfasına girin. Üyeler Siparişlerim’den de bakabilir.",
        )
    )
    await db.commit()
