"""Hierarchical country → province → city dataset for checkout and B2B forms."""

from __future__ import annotations

import json
from pathlib import Path

COUNTRIES = [
    {"code": "IR", "name": {"fa": "ایران", "en": "Iran", "ar": "إيران", "tr": "İran"}},
    {"code": "TR", "name": {"fa": "ترکیه", "en": "Türkiye", "ar": "تركيا", "tr": "Türkiye"}},
    {"code": "AE", "name": {"fa": "امارات", "en": "United Arab Emirates", "ar": "الإمارات", "tr": "BAE"}},
    {"code": "IQ", "name": {"fa": "عراق", "en": "Iraq", "ar": "العراق", "tr": "Irak"}},
    {"code": "AF", "name": {"fa": "افغانستان", "en": "Afghanistan", "ar": "أفغانستان", "tr": "Afganistan"}},
    {"code": "DE", "name": {"fa": "آلمان", "en": "Germany", "ar": "ألمانيا", "tr": "Almanya"}},
    {"code": "FR", "name": {"fa": "فرانسه", "en": "France", "ar": "فرنسا", "tr": "Fransa"}},
    {"code": "GB", "name": {"fa": "بریتانیا", "en": "United Kingdom", "ar": "المملكة المتحدة", "tr": "Birleşik Krallık"}},
    {"code": "IT", "name": {"fa": "ایتالیا", "en": "Italy", "ar": "إيطاليا", "tr": "İtalya"}},
    {"code": "US", "name": {"fa": "ایالات متحده", "en": "United States", "ar": "الولايات المتحدة", "tr": "ABD"}},
    {"code": "CA", "name": {"fa": "کانادا", "en": "Canada", "ar": "كندا", "tr": "Kanada"}},
    {"code": "AU", "name": {"fa": "استرالیا", "en": "Australia", "ar": "أستراليا", "tr": "Avustralya"}},
]

# Existing curated labels/order remain first. Every other ISO destination is
# available for RFQs; shipping and legal feasibility still require seller review.
_known_codes = {row['code'] for row in COUNTRIES}
COUNTRIES.extend(row for row in json.loads((Path(__file__).resolve().parents[1]/'data'/'countries.json').read_text(encoding='utf-8'))
                 if row['code'] not in _known_codes)

# province code -> {name, cities: [{code, name}]}
_IR = {
    "tehran": ("تهران", "Tehran", ["تهران", "ری", "شمیرانات", "اسلامشهر", "قدس", "ورامین"]),
    "alborz": ("البرز", "Alborz", ["کرج", "فردیس", "نظرآباد", "هشتگرد"]),
    "isfahan": ("اصفهان", "Isfahan", ["اصفهان", "کاشان", "نجف‌آباد", "شاهین‌شهر"]),
    "razavi-khorasan": ("خراسان رضوی", "Razavi Khorasan", ["مشهد", "نیشابور", "سبزوار", "تربت حیدریه"]),
    "fars": ("فارس", "Fars", ["شیراز", "مرودشت", "جهرم", "کازرون"]),
    "east-azerbaijan": ("آذربایجان شرقی", "East Azerbaijan", ["تبریز", "مراغه", "مرند", "اهر"]),
    "west-azerbaijan": ("آذربایجان غربی", "West Azerbaijan", ["ارومیه", "خوی", "مهاباد", "میاندوآب"]),
    "mazandaran": ("مازندران", "Mazandaran", ["ساری", "بابل", "آمل", "قائم‌شهر"]),
    "gilan": ("گیلان", "Gilan", ["رشت", "انزلی", "لاهیجان", "لنگرود"]),
    "khuzestan": ("خوزستان", "Khuzestan", ["اهواز", "آبادان", "دزفول", "خرمشهر"]),
    "kerman": ("کرمان", "Kerman", ["کرمان", "رفسنجان", "سیرجان", "جیرفت"]),
    "qom": ("قم", "Qom", ["قم"]),
    "qazvin": ("قزوین", "Qazvin", ["قزوین", "الوند", "تاکستان"]),
    "markazi": ("مرکزی", "Markazi", ["اراک", "ساوه", "خمین"]),
    "hamadan": ("همدان", "Hamadan", ["همدان", "ملایر", "نهاوند"]),
    "yazd": ("یزد", "Yazd", ["یزد", "اردکان", "میبد"]),
    "semnan": ("سمنان", "Semnan", ["سمنان", "شاهرود", "دامغان", "گرمسار"]),
    "golestan": ("گلستان", "Golestan", ["گرگان", "گنبد کاووس", "علی‌آباد"]),
    "ardabil": ("اردبیل", "Ardabil", ["اردبیل", "پارس‌آباد", "خلخال"]),
    "kermanshah": ("کرمانشاه", "Kermanshah", ["کرمانشاه", "اسلام‌آباد غرب", "سنقر"]),
    "kurdistan": ("کردستان", "Kurdistan", ["سنندج", "سقز", "مریوان", "بانه"]),
    "lorestan": ("لرستان", "Lorestan", ["خرم‌آباد", "بروجرد", "دورود"]),
    "bushehr": ("بوشهر", "Bushehr", ["بوشهر", "برازجان", "کنگان"]),
    "hormozgan": ("هرمزگان", "Hormozgan", ["بندرعباس", "قشم", "کیش", "میناب"]),
    "sistan": ("سیستان و بلوچستان", "Sistan and Baluchestan", ["زاهدان", "چابهار", "ایرانشهر"]),
    "south-khorasan": ("خراسان جنوبی", "South Khorasan", ["بیرجند", "قائن", "فردوس"]),
    "north-khorasan": ("خراسان شمالی", "North Khorasan", ["بجنورد", "شیروان", "اسفراین"]),
    "chaharmahal": ("چهارمحال و بختیاری", "Chaharmahal and Bakhtiari", ["شهرکرد", "بروجن", "فارسان"]),
    "kohgiluyeh": ("کهگیلویه و بویراحمد", "Kohgiluyeh and Boyer-Ahmad", ["یاسوج", "دوگنبدان", "دهدشت"]),
    "ilam": ("ایلام", "Ilam", ["ایلام", "دهلران", "آبدانان"]),
    "zanjan": ("زنجان", "Zanjan", ["زنجان", "ابهر", "خدابنده"]),
}

_TR_PROVINCES = {
    "adana": ("آدانا", "Adana", ["Adana", "Ceyhan", "Kozan"]),
    "adiyaman": ("آدیامان", "Adıyaman", ["Adıyaman"]),
    "afyonkarahisar": ("افیون", "Afyonkarahisar", ["Afyonkarahisar"]),
    "agri": ("آغری", "Ağrı", ["Ağrı"]),
    "amasya": ("آماسیا", "Amasya", ["Amasya"]),
    "ankara": ("آنکارا", "Ankara", ["Ankara", "Çankaya", "Keçiören", "Yenimahalle"]),
    "antalya": ("آنتالیا", "Antalya", ["Antalya", "Alanya", "Manavgat", "Kemer"]),
    "artvin": ("آرتوین", "Artvin", ["Artvin"]),
    "aydin": ("آیدین", "Aydın", ["Aydın", "Kuşadası", "Didim"]),
    "balikesir": ("بالیکسیر", "Balıkesir", ["Balıkesir", "Bandırma"]),
    "bilecik": ("بیله‌جیک", "Bilecik", ["Bilecik"]),
    "bingol": ("بینگول", "Bingöl", ["Bingöl"]),
    "bitlis": ("بتلیس", "Bitlis", ["Bitlis", "Tatvan"]),
    "bolu": ("بولو", "Bolu", ["Bolu"]),
    "burdur": ("بوردور", "Burdur", ["Burdur"]),
    "bursa": ("بورسا", "Bursa", ["Bursa", "Nilüfer", "Osmangazi", "Yıldırım"]),
    "canakkale": ("چاناق‌قلعه", "Çanakkale", ["Çanakkale"]),
    "cankiri": ("چانقیری", "Çankırı", ["Çankırı"]),
    "corum": ("چوروم", "Çorum", ["Çorum"]),
    "denizli": ("دنیزلی", "Denizli", ["Denizli", "Pamukkale"]),
    "diyarbakir": ("دیاربکر", "Diyarbakır", ["Diyarbakır"]),
    "edirne": ("ادیرنه", "Edirne", ["Edirne"]),
    "elazig": ("الازیغ", "Elazığ", ["Elazığ"]),
    "erzincan": ("ارزنجان", "Erzincan", ["Erzincan"]),
    "erzurum": ("ارزروم", "Erzurum", ["Erzurum"]),
    "eskisehir": ("اسکی‌شهر", "Eskişehir", ["Eskişehir"]),
    "gaziantep": ("غازی‌عینتاب", "Gaziantep", ["Gaziantep", "Şahinbey"]),
    "giresun": ("گیره‌سون", "Giresun", ["Giresun"]),
    "gumushane": ("گوموش‌خانه", "Gümüşhane", ["Gümüşhane"]),
    "hakkari": ("حکاری", "Hakkâri", ["Hakkâri"]),
    "hatay": ("هاتای", "Hatay", ["Antakya", "İskenderun"]),
    "isparta": ("اسپارتا", "Isparta", ["Isparta"]),
    "mersin": ("مرسین", "Mersin", ["Mersin", "Tarsus"]),
    "istanbul": ("استانبول", "Istanbul", ["Istanbul", "Kadıköy", "Beşiktaş", "Üsküdar", "Fatih", "Şişli", "Bakırköy"]),
    "izmir": ("ازمیر", "İzmir", ["İzmir", "Konak", "Bornova", "Karşıyaka", "Çeşme"]),
    "kars": ("قارص", "Kars", ["Kars"]),
    "kastamonu": ("کاستامونو", "Kastamonu", ["Kastamonu"]),
    "kayseri": ("قیصریه", "Kayseri", ["Kayseri"]),
    "kirklareli": ("قیرق‌لارلی", "Kırklareli", ["Kırklareli"]),
    "kirsehir": ("قرشهر", "Kırşehir", ["Kırşehir"]),
    "kocaeli": ("قوجاایلی", "Kocaeli", ["İzmit", "Gebze"]),
    "konya": ("قونیه", "Konya", ["Konya", "Selçuklu"]),
    "kutahya": ("کوتاهیه", "Kütahya", ["Kütahya"]),
    "malatya": ("ملاتیا", "Malatya", ["Malatya"]),
    "manisa": ("مانیسا", "Manisa", ["Manisa"]),
    "kahramanmaras": ("قهرمان‌مرعش", "Kahramanmaraş", ["Kahramanmaraş"]),
    "mardin": ("ماردین", "Mardin", ["Mardin", "Midyat"]),
    "mugla": ("موغله", "Muğla", ["Muğla", "Bodrum", "Fethiye", "Marmaris"]),
    "mus": ("موش", "Muş", ["Muş"]),
    "nevsehir": ("نوشهر", "Nevşehir", ["Nevşehir", "Ürgüp"]),
    "nigde": ("نیغده", "Niğde", ["Niğde"]),
    "ordu": ("اردو", "Ordu", ["Ordu"]),
    "rize": ("ریزه", "Rize", ["Rize"]),
    "sakarya": ("ساکاریا", "Sakarya", ["Adapazarı"]),
    "samsun": ("سامسون", "Samsun", ["Samsun"]),
    "siirt": ("سعرد", "Siirt", ["Siirt"]),
    "sinop": ("سینوپ", "Sinop", ["Sinop"]),
    "sivas": ("سیواس", "Sivas", ["Sivas"]),
    "tekirdag": ("تکیر داغ", "Tekirdağ", ["Tekirdağ", "Çorlu"]),
    "tokat": ("توقات", "Tokat", ["Tokat"]),
    "trabzon": ("ترابزون", "Trabzon", ["Trabzon"]),
    "tunceli": ("تونجلی", "Tunceli", ["Tunceli"]),
    "sanliurfa": ("شانلی‌اورفا", "Şanlıurfa", ["Şanlıurfa"]),
    "usak": ("اوشاک", "Uşak", ["Uşak"]),
    "van": ("وان", "Van", ["Van"]),
    "yozgat": ("یوزگات", "Yozgat", ["Yozgat"]),
    "zonguldak": ("زونگولداک", "Zonguldak", ["Zonguldak"]),
    "aksaray": ("آق‌سرای", "Aksaray", ["Aksaray"]),
    "bayburt": ("بایبورت", "Bayburt", ["Bayburt"]),
    "karaman": ("قرامان", "Karaman", ["Karaman"]),
    "kirikkale": ("قیریق‌قلعه", "Kırıkkale", ["Kırıkkale"]),
    "batman": ("باتمان", "Batman", ["Batman"]),
    "sirnak": ("شرناق", "Şırnak", ["Şırnak"]),
    "bartin": ("بارتن", "Bartın", ["Bartın"]),
    "ardahan": ("آرداهان", "Ardahan", ["Ardahan"]),
    "igdir": ("ایغدیر", "Iğdır", ["Iğdır"]),
    "yalova": ("یالوا", "Yalova", ["Yalova"]),
    "karabuk": ("قرابوک", "Karabük", ["Karabük"]),
    "kilis": ("کیلیس", "Kilis", ["Kilis"]),
    "osmaniye": ("عثمانیه", "Osmaniye", ["Osmaniye"]),
    "duzce": ("دوزجه", "Düzce", ["Düzce"]),
}


_GENERIC = {
    "TR": _TR_PROVINCES,
    "AE": {
        "dubai": ("دبی", "Dubai", ["Dubai", "Jebel Ali"]),
        "abu-dhabi": ("ابوظبی", "Abu Dhabi", ["Abu Dhabi"]),
        "sharjah": ("شارجه", "Sharjah", ["Sharjah"]),
    },
    "IQ": {
        "baghdad": ("بغداد", "Baghdad", ["Baghdad"]),
        "basra": ("بصره", "Basra", ["Basra"]),
        "erbil": ("اربیل", "Erbil", ["Erbil"]),
    },
    "AF": {
        "kabul": ("کابل", "Kabul", ["Kabul"]),
        "herat": ("هرات", "Herat", ["Herat"]),
        "mazar": ("مزار شریف", "Mazar-i-Sharif", ["Mazar-i-Sharif"]),
    },
    "DE": {
        "berlin": ("برلین", "Berlin", ["Berlin"]),
        "bavaria": ("باواریا", "Bavaria", ["Munich", "Nuremberg"]),
        "nrw": ("نوردراین-وستفالن", "North Rhine-Westphalia", ["Cologne", "Düsseldorf"]),
    },
    "FR": {
        "idf": ("ایل-دو-فرانس", "Île-de-France", ["Paris"]),
        "paca": ("پروانس", "Provence-Alpes-Côte d'Azur", ["Marseille", "Nice"]),
        "ara": ("اوورن-رون-آلپ", "Auvergne-Rhône-Alpes", ["Lyon"]),
    },
    "GB": {
        "england": ("انگلستان", "England", ["London", "Manchester", "Birmingham"]),
        "scotland": ("اسکاتلند", "Scotland", ["Edinburgh", "Glasgow"]),
    },
    "IT": {
        "lazio": ("لاتزیو", "Lazio", ["Rome"]),
        "lombardy": ("لومباردی", "Lombardy", ["Milan"]),
        "liguria": ("لیگوریا", "Liguria", ["Genoa"]),
    },
    "US": {
        "california": ("کالیفرنیا", "California", ["Los Angeles", "San Francisco", "San Diego"]),
        "new-york": ("نیویورک", "New York", ["New York", "Buffalo"]),
        "texas": ("تگزاس", "Texas", ["Houston", "Dallas", "Austin"]),
        "illinois": ("ایلینوی", "Illinois", ["Chicago"]),
    },
    "CA": {
        "ontario": ("انتاریو", "Ontario", ["Toronto", "Ottawa"]),
        "quebec": ("کبک", "Quebec", ["Montreal", "Quebec City"]),
        "bc": ("بریتیش کلمبیا", "British Columbia", ["Vancouver"]),
    },
    "AU": {
        "nsw": ("نیو ساوت ولز", "New South Wales", ["Sydney"]),
        "vic": ("ویکتوریا", "Victoria", ["Melbourne"]),
        "qld": ("کوئینزلند", "Queensland", ["Brisbane"]),
    },
}


def _named(fa: str, en: str) -> dict[str, str]:
    return {"fa": fa, "en": en, "ar": en, "tr": en}


def _provinces_for(country: str) -> list[dict]:
    if country == "IR":
        source = _IR
    else:
        source = _GENERIC.get(country, {})
    rows = []
    for code, (fa, en, cities) in source.items():
        rows.append(
            {
                "code": code,
                "name": _named(fa, en),
                "cities": [{"code": city, "name": _named(city, city)} for city in cities],
            }
        )
    return rows


def location_tree(locale: str = "fa") -> dict:
    def label(names: dict[str, str]) -> str:
        return names.get(locale) or names.get("fa") or names.get("en") or ""

    countries = []
    for item in COUNTRIES:
        provinces = []
        for province in _provinces_for(item["code"]):
            provinces.append(
                {
                    "code": province["code"],
                    "name": label(province["name"]),
                    "cities": [{"code": c["code"], "name": label(c["name"])} for c in province["cities"]],
                }
            )
        countries.append({"code": item["code"], "name": label(item["name"]), "provinces": provinces})
    return {"countries": countries}


def list_countries(locale: str = "fa") -> list[dict]:
    def label(names: dict[str, str]) -> str:
        return names.get(locale) or names.get("fa") or names.get("en") or ""

    return [{"code": item["code"], "name": label(item["name"])} for item in COUNTRIES]


def list_provinces(country: str, locale: str = "fa") -> list[dict]:
    def label(names: dict[str, str]) -> str:
        return names.get(locale) or names.get("fa") or names.get("en") or names.get("tr") or ""

    return [{"code": item["code"], "name": label(item["name"])} for item in _provinces_for(country)]


def list_cities(country: str, province: str, locale: str = "fa") -> list[dict]:
    def label(names: dict[str, str]) -> str:
        return names.get(locale) or names.get("fa") or names.get("en") or names.get("tr") or ""

    match = next(
        (p for p in _provinces_for(country) if p["code"] == province or p["name"]["fa"] == province or p["name"]["en"] == province),
        None,
    )
    if not match:
        return []
    return [{"code": c["code"], "name": label(c["name"])} for c in match["cities"]]


def is_valid_location(country: str, province: str | None, city: str | None) -> bool:
    if country not in {row['code'] for row in COUNTRIES}:
        return False
    if country != 'IR':
        # The curated city list is a convenience, never a geographic service limit.
        return bool(city and city.strip())
    provinces = _provinces_for(country)
    if not provinces:
        return bool(country)
    if not province:
        return False
    match = next((p for p in provinces if p["code"] == province or p["name"]["fa"] == province or p["name"]["en"] == province), None)
    if not match:
        return False
    if not city:
        return False
    return any(c["code"] == city or c["name"]["fa"] == city or c["name"]["en"] == city for c in match["cities"])
