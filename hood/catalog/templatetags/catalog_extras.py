# -*- coding: utf-8 -*-
"""
فیلترهای کمکی نمایش در قالب‌ها — بدون هیچ تغییری در مدل‌ها یا دیتابیس.
"""
import os

from django import template
from django.contrib.staticfiles.finders import find as find_static
from django.templatetags.static import static as static_url

register = template.Library()


def versioned_static(path):
    """
    آدرس فایل استاتیک همراه با شماره نسخه بر اساس زمان آخرین ویرایش فایل.
    با این کار وقتی عکسی را با همان نام قبلی ویرایش یا جایگزین می‌کنید،
    مرورگر بلافاصله نسخه جدید را بارگذاری می‌کند و با کش قدیمی اشتباه نمی‌شود.
    """
    rel = str(path)
    url = static_url(rel)
    full_path = find_static(rel)
    if full_path and os.path.isfile(full_path):
        try:
            mtime = int(os.path.getmtime(full_path))
            return f"{url}?v={mtime}"
        except OSError:
            pass
    return url

FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def _category_chain(category):
    """فهرست دسته از ریشه تا خود دسته (با محافظ در برابر چرخه)."""
    chain = []
    seen = set()
    current = category
    depth = 0
    while current is not None and current.pk not in seen and depth < 8:
        chain.append(current)
        seen.add(current.pk)
        if current.parent_id is None:
            break
        current = current.parent
        depth += 1
    chain.reverse()
    return chain


@register.filter
def root_category(category):
    """دسته ریشه (سینک، هود، اجاق گاز، فر) را برمی‌گرداند."""
    chain = _category_chain(category)
    return chain[0] if chain else None


@register.filter
def root_category_name(category):
    root = root_category(category)
    return root.name if root else (category.name if category else "")


@register.filter
def series_label(product):
    """برچسب سری محصول در صورت تعلق به سری پلاس یا مکس."""
    if not product or not product.category:
        return ""
    slugs = {cat.slug for cat in _category_chain(product.category)}
    if "hobs-steel-plus" in slugs:
        return "سری پلاس"
    if "hobs-glass-max" in slugs:
        return "سری مکس"
    return ""


@register.filter
def card_category_name(product):
    """نام دسته‌بندی قابل فهم روی کارت محصول (مثلاً «اجاق گاز استیل» به جای «سری پلاس»)."""
    if not product or not product.category:
        return ""
    cat = product.category
    if series_label(product):
        return cat.parent.name if cat.parent else root_category_name(cat)
    return cat.name


@register.filter
def fa_digits(value):
    if value is None:
        return ""
    return str(value).translate(FA_DIGITS)


@register.filter
def static_v(name):
    """فیلتر نسخه‌دار کردن عکس‌های استاتیک برای جلوگیری از کش قدیمی مرورگر."""
    return versioned_static(name)


@register.filter
def startswith(value, arg):
    return str(value or "").startswith(str(arg or ""))


@register.simple_tag(takes_context=True)
def filter_link(context, param, value=""):
    """لینک فیلتر پویا با نام پارامتر متغیر؛ سایر فیلترهای فعال حفظ می‌شوند."""
    request = context["request"]
    params = request.GET.copy()
    params.pop("page", None)

    if value == "" or value is None:
        params.pop(param, None)
    else:
        params[param] = str(value)

    encoded = params.urlencode()
    return f"?{encoded}" if encoded else request.path


@register.simple_tag(takes_context=True)
def query_transform(context, **kwargs):
    """
    ساخت کوئری‌استرینگ تمیز روی همان صفحه فعلی.
    با تغییر فیلترها شماره صفحه به ابتدا برمی‌گردد؛ مقدار خالی یا None حذف می‌شود.
    """
    request = context["request"]
    params = request.GET.copy()
    params.pop("page", None)

    for key, value in kwargs.items():
        if value is None or value == "":
            params.pop(key, None)
        else:
            params[key] = str(value)

    encoded = params.urlencode()
    return f"?{encoded}" if encoded else request.path
