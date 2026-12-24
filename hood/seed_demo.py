# -*- coding: utf-8 -*-
"""
seed_demo.py — دیتای نمایشی برای نمایش ظاهر سایت به کارفرما (DEMO ONLY)

این فایل را کنار manage.py بگذار (داخل پوشه‌ی hood پروژه) و اجرا کن:
    py seed_demo.py

چه کار می‌کند؟
- هر ۱۲ دسته را می‌سازد/آپدیت می‌کند (هود مخفی و نیمه‌مخفی ادغام شده، پلاس/مکس سر جاشونن).
- ۲۷ محصول نمونه وارد می‌کند تا هر دسته‌ی برگ حداقل ۲-۳ محصول داشته باشد.
- اسم برند «سارگاتی» در هیچ عنوانی نیست.
- عکس‌ها موقت‌اند: از پوشه‌ی front/izago-landing/assets/img کپی می‌شوند داخل media/demo/.
  بعداً با عکس واقعی هر محصول جایگزین می‌شوند.
- چند مقدار (مثل تعداد شعله بعضی مدل‌ها) برای نمایش ساخته شده‌اند و قبل از لانچ
  باید با کاتالوگ واقعی تطبیق داده شوند. این اسکریپت دیتای نهایی نیست.

اجرا چندباره بی‌ضرر است (update_or_create + پاک‌کردن و ساخت مجدد ویژگی‌ها).
اسکریپت قدیمی seed_catalog.py را دیگر اجرا نکن.
"""

import os
import shutil
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hood.settings")

import django

django.setup()

from django.conf import settings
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
    ("هود مخفی و نیمه‌مخفی", "hoods-hidden-semi", "hoods", 1),
    ("هود کلاسیک", "hoods-classic", "hoods", 2),
    ("اجاق گاز", "hobs", None, 3),
    ("اجاق گاز استیل", "hobs-steel", "hobs", 1),
    ("سری پلاس", "hobs-steel-plus", "hobs-steel", 1),
    ("اجاق گاز شیشه‌ای", "hobs-glass", "hobs", 2),
    ("سری مکس", "hobs-glass-max", "hobs-glass", 1),
    ("فر", "ovens", None, 4),
]

# ============================================================
# ویژگی‌های مشترک (هر محصول فقط زیرمجموعه‌ی برجسته‌اش را می‌گیرد)
# ============================================================
FEATURES = {
    "steel_sink": [
        "استنلس استیل مرغوب ۳۰۴",
        "سینی عمق داده شده",
        "لگن بزرگ و عمیق",
        "عایق صداگیر زیر لگن",
    ],
    "granite_sink": [
        "ساخته‌شده از پودر گرانیت طبیعی",
        "رزین کوره‌ای باکیفیت",
        "کاملاً دست‌ساز",
        "نصب توکار",
    ],
    "hood_hidden": [
        "مجهز به موتور دایکست آلومینیومی",
        "موتور توربو پلاس بهینه‌یافته و بی‌صدا",
        "پنل جاذب صدا (آکوستیک)",
        "سیستم ایمنی ترموگارد",
        "صفحه لمسی و ریموت کنترل",
    ],
    "hood_classic": [
        "موتور دایکست آلومینیومی",
        "موتور توربو پلاس بهینه‌یافته و بی‌صدا",
        "پنل جاذب صدا (آکوستیک)",
        "سیستم ایمنی ترموگارد",
    ],
    "hob_steel": [
        "شیرهای یکپارچه آلومینیومی",
        "صفحه استیل مرغوب ۳۰۴",
        "بوبین‌های ارکلی اسپانیا",
        "ترموکوپل سریع",
        "شبکه چدنی مرغوب",
    ],
    "hob_plus": [
        "شیرهای یکپارچه آلومینیومی",
        "بوبین‌های ارکلی اسپانیا",
        "سرشعله پلوپز سه ژیگلو",
        "سیستم پاشش چندنقطه‌ای",
    ],
    "hob_glass": [
        "شیرهای یکپارچه آلومینیومی",
        "بوبین‌های ارکلی اسپانیا",
        "ترانس پرقدرت ساخت ترکیه",
        "شیشه سکوریت مقاوم",
    ],
    "hob_max": [
        "مجهز به دو عدد پلوپز",
        "سرشعله‌های سری جدید ارتقایافته",
        "سیستم پاشش چندنقطه‌ای",
        "جرقه‌زنی اتوماتیک",
    ],
    "oven": [
        "شاسی یکپارچه تقویت‌شده",
        "حسگر هوشمند لمسی",
        "درب سه‌جداره و لولای آرام‌بند",
        "فن کانوکشن",
        "کابین آسان‌تمیز‌شونده",
    ],
}

SINK_680_FEATURES = [
    "استنلس استیل مرغوب ۳۰۴",
    "سینی عمق داده شده",
    "لگن بزرگ و عمیق ۲۲ سانت",
    "مجهز عایق صداگیر زیر لگن",
    "لبه دوبل یک تکه جهت حداکثر مقاومت ، ایمنی و زیبایی",
    "استحکام بالا و مقاوم در برابر فشار و ضربه",
    "مجهز به بست های فلزی جهت آب بندی محصول پس از نصب",
    "مجهز به سبد استیل و تخته آشپزی بسیار با کیفیت",
    "آنتی باکتریال و ضد میکروب",
]


def P(title, model, slug, cat, dims, year, burners=None, install="",
      img="", preset=None, features=None, basin="", thickness=""):
    return {
        "title": title,
        "model_number": model,
        "slug": slug,
        "category_slug": cat,
        "installation_type": install,
        "dimensions": dims,
        "year_made": year,
        "burner_count": burners,
        "basin_count": basin,
        "thickness": thickness,
        "image_file": img,
        "features": features if features is not None else FEATURES[preset],
    }


# ============================================================
# محصولات نمونه — هر دسته‌ی برگ حداقل ۲ تا ۳ محصول
# ============================================================
PRODUCTS = [
    # سینک استیل
    P("680 automat", "680", "680-automat", "sinks-steel", "116 * 50", 2021,
      install="undermount", img="product-sink.jpg", features=SINK_680_FEATURES,
      basin="2", thickness="2.34"),
    P("سینک استیل مدل 780", "780", "780", "sinks-steel", "120 × 60 cm", 2021,
      install="undermount", img="about-kitchen.jpg", preset="steel_sink"),
    P("سینک استیل مدل 620", "620", "620", "sinks-steel", "100 × 50 cm", 2021,
      install="undermount", img="gallery-marble-left.jpg", preset="steel_sink"),
    # سینک گرانیتی
    P("سینک گرانیتی مدل 300", "300", "300", "sinks-granite", "50 × 115 cm", 2020,
      install="undermount", img="hero-marble.jpg", preset="granite_sink"),
    P("سینک گرانیتی مدل 370", "370", "370", "sinks-granite", "50 × 115 cm", 2020,
      install="undermount", img="gallery-hood-stove.jpg", preset="granite_sink"),
    P("سینک گرانیتی مدل 600", "600", "600", "sinks-granite", "50 × 115 cm", 2020,
      install="undermount", img="hero-kitchen.jpg", preset="granite_sink"),
    # هود مخفی و نیمه‌مخفی (ادغام‌شده)
    P("هود مخفی مدل 318B", "318B", "318b", "hoods-hidden-semi", "75 cm", 2020,
      img="product-hood-hidden.jpg", preset="hood_hidden"),
    P("هود مخفی مدل 318S", "318S", "318s", "hoods-hidden-semi", "75 cm", 2020,
      img="product-hood-steel.jpg", preset="hood_hidden"),
    P("هود نیمه‌مخفی مدل 319B", "319B", "319b", "hoods-hidden-semi", "75 cm", 2020,
      img="hero-hood.jpg", preset="hood_hidden"),
    P("هود نیمه‌مخفی مدل 317S", "317S", "317s", "hoods-hidden-semi", "70 cm", 2020,
      img="product-hood-black.jpg", preset="hood_hidden"),
    # هود کلاسیک
    P("هود کلاسیک مدل 300X", "300X", "300x", "hoods-classic", "90 cm", 2020,
      img="product-hood-black.jpg", preset="hood_classic"),
    P("هود کلاسیک مدل 304", "304", "304", "hoods-classic", "90 cm", 2020,
      img="product-hood-steel.jpg", preset="hood_classic"),
    P("هود کلاسیک مدل 310", "310", "310", "hoods-classic", "90 cm", 2020,
      img="hero-hood.jpg", preset="hood_classic"),
    # اجاق استیل
    P("اجاق گاز استیل مدل 196", "196", "196", "hobs-steel", "70 × 30 cm", 2018,
      burners=3, install="undermount", img="product-hob-steel.jpg", preset="hob_steel"),
    P("اجاق گاز استیل مدل 151", "151", "151", "hobs-steel", "89 × 51 cm", 2019,
      burners=5, install="undermount", img="hero-kitchen.jpg", preset="hob_steel"),
    P("اجاق گاز استیل مدل 152", "152", "152", "hobs-steel", "89 × 51 cm", 2019,
      burners=4, install="undermount", img="product-hob-steel.jpg", preset="hob_steel"),
    # اجاق استیل سری پلاس
    P("اجاق گاز استیل سری پلاس مدل 151PLUS", "151PLUS", "151plus", "hobs-steel-plus", "89 × 51 cm", 2021,
      burners=5, install="undermount", img="product-hob-black.jpg", preset="hob_plus"),
    P("اجاق گاز استیل سری پلاس مدل 152PLUS", "152PLUS", "152plus", "hobs-steel-plus", "89 × 51 cm", 2021,
      burners=5, install="undermount", img="product-hob-marble.jpg", preset="hob_plus"),
    P("اجاق گاز استیل سری پلاس مدل 160PLUS", "160PLUS", "160plus", "hobs-steel-plus", "89 × 51 cm", 2021,
      burners=4, install="undermount", img="hero-marble.jpg", preset="hob_plus"),
    # اجاق شیشه‌ای
    P("اجاق گاز شیشه‌ای مدل 243", "243", "243", "hobs-glass", "88 × 52 cm", 2021,
      burners=5, install="undermount", img="product-hob-black.jpg", preset="hob_glass"),
    P("اجاق گاز شیشه‌ای مدل 251", "251", "251", "hobs-glass", "88 × 52 cm", 2021,
      burners=5, install="undermount", img="product-hob-marble.jpg", preset="hob_glass"),
    P("اجاق گاز شیشه‌ای مدل 261", "261", "261", "hobs-glass", "88 × 52 cm", 2021,
      burners=4, install="undermount", img="hero-marble.jpg", preset="hob_glass"),
    # اجاق شیشه‌ای سری مکس
    P("اجاق گاز شیشه‌ای سری مکس مدل 266MAX", "266MAX", "266max", "hobs-glass-max", "92 × 52 cm", 2021,
      burners=5, install="undermount", img="product-hob-black.jpg", preset="hob_max"),
    P("اجاق گاز شیشه‌ای سری مکس مدل 246MAX", "246MAX", "246max", "hobs-glass-max", "92 × 52 cm", 2021,
      burners=5, install="undermount", img="product-hob-marble.jpg", preset="hob_max"),
    P("اجاق گاز شیشه‌ای سری مکس مدل 276MAX", "276MAX", "276max", "hobs-glass-max", "92 × 52 cm", 2021,
      burners=5, install="undermount", img="gallery-marble-left.jpg", preset="hob_max"),
    # فر
    P("فر توکار مدل F1101", "F1101", "f1101", "ovens", "60 × 60 × 59 cm", 2021,
      install="undermount", img="product-oven.jpg", preset="oven"),
    P("فر توکار مدل S1101", "S1101", "s1101", "ovens", "60 × 60 × 59 cm", 2021,
      install="undermount", img="gallery-hood-stove.jpg", preset="oven"),
]


def copy_demo_image(slug, source_name):
    """عکس نمایشی را از پوشه‌ی فرانت به media/demo کپی و مسیر نسبی‌اش را برمی‌گرداند."""
    if not source_name:
        return None
    # این اسکریپت کنار manage.py در پوشه‌ی hood است؛ ریشه‌ی ریپو یک سطح بالاتر است
    repo_root = Path(__file__).resolve().parent.parent
    src = repo_root / "front" / "izago-landing" / "assets" / "img" / source_name
    if not src.exists():
        print(f"[WARN] demo image missing: {src}")
        return None
    dest_dir = Path(settings.MEDIA_ROOT) / "demo"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"{slug}.jpg"
    shutil.copyfile(src, dest)
    return f"demo/{slug}.jpg"


@transaction.atomic
def main():
    # هشدار: اگر دسته‌ی قدیمی نیمه‌مخفی هنوز هست، دستش نمی‌زنیم (بعداً دستی حذفش کن)
    if Category.objects.filter(slug="hoods-semi-hidden").exists():
        print("[WARN] old category 'hoods-semi-hidden' still exists in DB (not deleted by script)")

    by_slug = {}
    for name, slug, parent_slug, order in CATEGORIES:
        parent = by_slug.get(parent_slug) if parent_slug else None
        category, _ = Category.objects.update_or_create(
            slug=slug, defaults={"name": name, "parent": parent, "order": order}
        )
        by_slug[slug] = category
    print(f"[OK] categories ready: {len(by_slug)}")

    for row in PRODUCTS:
        features = row.pop("features")
        img_name = row.pop("image_file")
        cat_slug = row.pop("category_slug")
        defaults = dict(row)
        defaults["category"] = by_slug[cat_slug]
        defaults["is_active"] = True
        defaults["description"] = ""
        image_path = copy_demo_image(row["slug"], img_name)
        if image_path:
            defaults["image"] = image_path

        product, created = Product.objects.update_or_create(
            model_number=defaults.pop("model_number"),
            defaults=defaults,
        )
        # slug را جداگانه ست می‌کنیم تا اگر قبلاً دستی ست شده بود، تثبیت شود
        if product.slug != row["slug"]:
            product.slug = row["slug"]
            product.save(update_fields=["slug"])

        product.features.all().delete()
        ProductFeature.objects.bulk_create(
            [ProductFeature(product=product, text=t, order=i)
             for i, t in enumerate(features, start=1)]
        )
        print(f"[OK] {product.model_number}: {'created' if created else 'updated'}")

    print("-" * 50)
    print(f"Categories: {Category.objects.count()}")
    print(f"Products:   {Product.objects.count()} (demo managed: {len(PRODUCTS)})")
    print(f"Features:   {ProductFeature.objects.count()}")
    for slug, cat in by_slug.items():
        print(f"  {slug}: {cat.products.count()}")


if __name__ == "__main__":
    main()
