# -*- coding: utf-8 -*-
"""
seed_catalog.py — ورود یکجای کاتالوگ نمونه (۱۳ دسته + ۴ محصول)

این فایل را دقیقاً کنار manage.py بگذار (داخل پوشه‌ی hood پروژه) و اجرا کن:
    py seed_catalog.py

فلسفه‌ی اسکریپت:
- update_or_create یعنی: اگر رکوردی با این شناسه هست آپدیتش کن، اگر نیست بساز.
  پس اسکریپت را چند بار هم اجرا کنی، محصول/دسته تکراری ساخته نمی‌شود.
- کل کار داخل transaction انجام می‌شود؛ یعنی یا همه‌چیز کامل ثبت می‌شود یا هیچ‌چیز (نصف‌کاره نمی‌مونه).
- ویژگی‌های هر محصول (ProductFeature) اول پاک و بعد از نو ساخته می‌شوند تا موقع اجرای مجدد دوبل نشوند.
- عکس‌ها عمداً خالی‌اند؛ قدم بعد استخراج عکس از صفحات PDF است.
- این اسکریپت فقط برای دیتابیس توسعه است، نه پروداکشن.
"""

import os

# --- راه‌اندازی جنگو قبل از ایمپورت مدل‌ها ---
# فلسفه: مدل‌های جنگو قبل از آماده شدن App Registry قابل استفاده نیستن؛
# برای همین اول تنظیمات را معرفی می‌کنیم، بعد setup، و تازه بعدش مدل‌ها را import می‌کنیم.
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hood.settings")

import django

django.setup()

from django.db import transaction

from catalog.models import Category, Product, ProductFeature


# ============================================================
# دسته‌ها: (نام، slug، والد، ترتیب) — والدها قبل از فرزندها
# ============================================================
CATEGORIES = [
    ("سینک", "sinks", None, 1),
    ("سینک استیل", "sinks-steel", "sinks", 1),
    ("سینک گرانیتی", "sinks-granite", "sinks", 2),
    ("هود", "hoods", None, 2),
    ("هود مخفی", "hoods-hidden", "hoods", 1),
    ("هود نیمه‌مخفی", "hoods-semi-hidden", "hoods", 2),
    ("هود کلاسیک", "hoods-classic", "hoods", 3),
    ("اجاق گاز", "hobs", None, 3),
    ("اجاق گاز استیل", "hobs-steel", "hobs", 1),
    ("سری پلاس", "hobs-steel-plus", "hobs-steel", 1),
    ("اجاق گاز شیشه‌ای", "hobs-glass", "hobs", 2),
    ("سری مکس", "hobs-glass-max", "hobs-glass", 1),
    ("فر", "ovens", None, 4),
]

# ============================================================
# محصولات: یک نمونه از هر خانواده (داده استخراج‌شده از PDF سارگاتی)
# فیلدهایی که برای یک محصول صدق نمی‌کند، خالی/هیچ می‌ماند.
# ============================================================
PRODUCTS = [
    {
        "title": "680 automat",
        "model_number": "680",
        "category_slug": "sinks-steel",
        "installation_type": "undermount",
        "dimensions": "116 * 50",
        "year_made": 2021,
        "description": "",
        "basin_count": "2",
        "thickness": "2.34",
        "burner_count": None,
        "features": [
            "استنلس استیل مرغوب ۳۰۴",
            "سینی عمق داده شده",
            "لگن بزرگ و عمیق ۲۲ سانت",
            "مجهز عایق صداگیر زیر لگن",
            "لبه دوبل یک تکه جهت حداکثر مقاومت ، ایمنی و زیبایی",
            "استحکام بالا و مقاوم در برابر فشار و ضربه",
            "مجهز به بست های فلزی جهت آب بندی محصول پس از نصب",
            "مجهز به سبد استیل و تخته آشپزی بسیار با کیفیت",
            "آنتی باکتریال و ضد میکروب",
        ],
    },
    {
        "title": "هود مخفی سارگاتی 318B",
        "model_number": "318B",
        "category_slug": "hoods-hidden",
        "installation_type": "",
        "dimensions": "75 cm",
        "year_made": 2020,
        "description": "",
        "basin_count": "",
        "thickness": "",
        "burner_count": None,
        "features": [
            "مجهز به موتور دایکست آلومینیومی",
            "موتور توربو پلاس بهینه‌یافته و بی‌صدا",
            "پنل جاذب صدا (آکوستیک)",
            "سیستم ایمنی ترموگارد",
            "صفحه لمسی و ریموت کنترل",
        ],
    },
    {
        "title": "اجاق گاز استیل سارگاتی 196",
        "model_number": "196",
        "category_slug": "hobs-steel",
        "installation_type": "undermount",
        "dimensions": "70 × 30 cm",
        "year_made": 2018,
        "description": "",
        "basin_count": "",
        "thickness": "",
        "burner_count": 3,
        "features": [
            "شیرهای یکپارچه آلومینیومی",
            "صفحه استیل مرغوب ۳۰۴",
            "بوبین‌های ارکلی اسپانیا",
            "سیستم ایمنی ترموکوپل سریع",
            "شبکه چدنی مرغوب",
        ],
    },
    {
        "title": "فر سارگاتی F1101",
        "model_number": "F1101",
        "category_slug": "ovens",
        "installation_type": "undermount",
        "dimensions": "60 × 60 × 59 cm",
        "year_made": 2021,
        "description": "",
        "basin_count": "",
        "thickness": "",
        "burner_count": None,
        "features": [
            "شاسی یکپارچه تقویت‌شده",
            "حسگر هوشمند لمسی",
            "درب سه‌جداره و لولای آرام‌بند",
            "فن کانوکشن",
            "کابین آسان‌تمیز‌شونده",
        ],
    },
]


@transaction.atomic
def main():
    # --- ساخت/آپدیت دسته‌ها ---
    by_slug = {}
    for name, slug, parent_slug, order in CATEGORIES:
        parent = by_slug.get(parent_slug) if parent_slug else None
        category, _created = Category.objects.update_or_create(
            slug=slug,
            defaults={"name": name, "parent": parent, "order": order},
        )
        by_slug[slug] = category
        print(f"[OK] category: {slug}")

    # --- ساخت/آپدیت محصولات و ویژگی‌هایشان ---
    for data in PRODUCTS:
        features = data.pop("features")
        category_slug = data.pop("category_slug")
        data["category"] = by_slug[category_slug]
        data["is_active"] = True

        product, created = Product.objects.update_or_create(
            model_number=data["model_number"],
            defaults=data,
        )
        # ویژگی‌ها: پاک کن و از نو بساز تا اجرای مجدد دوبل نشوند
        product.features.all().delete()
        ProductFeature.objects.bulk_create(
            [
                ProductFeature(product=product, text=text, order=i)
                for i, text in enumerate(features, start=1)
            ]
        )
        action = "created" if created else "updated"
        print(f"[OK] product {product.model_number}: {action} ({len(features)} features)")

    # --- خلاصه پایانی ---
    print("-" * 50)
    print(f"Categories: {Category.objects.count()}")
    print(f"Products:   {Product.objects.count()}")
    print(f"Features:   {ProductFeature.objects.count()}")
    for slug, cat in by_slug.items():
        print(f"  {slug}: {cat.products.count()} product(s)")


if __name__ == "__main__":
    main()
