# -*- coding: utf-8 -*-
from django.contrib.staticfiles.finders import find as find_static
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render
from django.templatetags.static import static as static_url

from .family_features import FAMILIES
from .templatetags.catalog_extras import versioned_static
from .models import Category, Product

CATEGORY_CARD_IMAGES = {
    "sinks": "catalog/img/sink-1.jpg",
    "hoods": "catalog/img/hood-1.png",
    "hobs": "catalog/img/gas-1.png",
    "ovens": "catalog/img/oven-1.png",
}

# ---------------------------------------------------------------------------
# شماره‌های تماس برند ایزاکو — برای ویرایش یا افزودن شماره، همین لیست را تغییر دهید.
# ---------------------------------------------------------------------------
CONTACT_PHONES = [
    {
        "label": "تلفن ثابت",
        "display": "02632407643",
        "tel": "02632407643",
        "copy": "02632407643",
    },
    {
        "label": "شماره موبایل ۱",
        "display": "09125390745",
        "tel": "09125390745",
        "copy": "09125390745",
    },
    {
        "label": "شماره موبایل ۲",
        "display": "09375390745",
        "tel": "09375390745",
        "copy": "09375390745",
    },
]

PER_PAGE = 12
FA_TRANSLATE = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa_num(value):
    return str(value).translate(FA_TRANSLATE)


def factory_image_url():
    """
    مسیر عکس کارخانه: با قرار دادن فایل factory در هر یک از فرمت‌های رایج در پوشه
    static/catalog/img به‌جای قاب موقت در صفحه اصلی و «درباره ما» نمایش داده می‌شود.
    """
    for filename in ("factory.webp", "factory.jpg", "factory.jpeg", "factory.png"):
        rel = f"catalog/img/{filename}"
        if find_static(rel):
            return versioned_static(rel)
    return ""


def in_category(queryset, category):
    """محصولات خود دسته + فرزندها + نوه‌ها (تجمیع زیرشاخه‌ها)."""
    return queryset.filter(
        Q(category=category)
        | Q(category__parent=category)
        | Q(category__parent__parent=category)
    )


def category_breadcrumbs(category):
    """فهرست دسته‌ها از ریشه تا دسته جاری برای نمایش مسیر صفحه."""
    chain = []
    seen = set()
    current = category
    while current is not None and current.pk not in seen and len(chain) < 8:
        chain.append(current)
        seen.add(current.pk)
        if current.parent_id is None:
            break
        current = current.parent
    chain.reverse()
    return chain


def apply_filters(request, queryset):
    """اعمال فیلترهای انتخاب‌شده روی کوئری‌ست؛ گزینه‌ها و مقادیر از دیتابیس خوانده می‌شوند."""
    category_slug = request.GET.get("category")
    if category_slug:
        category = Category.objects.filter(slug=category_slug).first()
        if category:
            queryset = in_category(queryset, category)

    burners = request.GET.get("burners")
    if burners:
        try:
            queryset = queryset.filter(burner_count=int(burners))
        except ValueError:
            pass  # مقدار نامعتبر نادیده گرفته می‌شود

    basins = request.GET.get("basins")
    if basins:
        queryset = queryset.filter(basin_count=basins)

    installation = request.GET.get("installation")
    valid_installations = {choice[0] for choice in Product.InstallationType.choices}
    if installation in valid_installations:
        queryset = queryset.filter(installation_type=installation)

    return queryset


def build_filter_groups(request, category, base_qs):
    """
    ساخت فهرست فیلترهای هر دسته کاملاً از روی دیتابیس:
    - زیرشاخه‌ها از رکوردهای فرزند Category در دیتابیس
    - مقادیر مشخصه‌ها از مقادیری که واقعاً روی محصولات این دسته ثبت شده‌اند
    - فیلترهای تک‌حالته (مثل اینکه همه محصولات توکار باشند) نشان داده نمی‌شوند.
    """
    groups = []

    # ۱) زیرشاخه‌ها از دیتابیس (جدول Category)
    children = list(category.children.all())
    if children:
        groups.append(
            {
                "param": "category",
                "label": "زیرشاخه",
                "selected": request.GET.get("category", ""),
                "options": [{"value": c.slug, "label": c.name} for c in children],
            }
        )

    # ۲) تعداد شعله از فیلد burner_count
    burners = sorted(
        {
            b
            for b in base_qs.filter(burner_count__isnull=False)
            .values_list("burner_count", flat=True)
            .distinct()
            if b
        }
    )
    if len(burners) > 1:
        groups.append(
            {
                "param": "burners",
                "label": "تعداد شعله",
                "selected": request.GET.get("burners", ""),
                "options": [
                    {"value": str(b), "label": f"{fa_num(b)} شعله"} for b in burners
                ],
            }
        )

    # ۳) تعداد لگن از فیلد basin_count (برای سینک، در صورت وجود مقادیر متنوع)
    basins = sorted(
        {
            b
            for b in base_qs.exclude(basin_count="")
            .values_list("basin_count", flat=True)
            .distinct()
            if b
        }
    )
    if len(basins) > 1:
        groups.append(
            {
                "param": "basins",
                "label": "تعداد لگن",
                "selected": request.GET.get("basins", ""),
                "options": [
                    {"value": b, "label": f"{fa_num(b)} لگن"} for b in basins
                ],
            }
        )

    # ۴) نوع نصب از فیلد installation_type (فقط وقتی بیش از یک نوع نصب در دیتابیس هست)
    raw_installations = set(
        base_qs.exclude(installation_type="")
        .values_list("installation_type", flat=True)
        .distinct()
    )
    installation_options = [
        {"value": value, "label": label}
        for value, label in Product.InstallationType.choices
        if value in raw_installations
    ]
    if len(installation_options) > 1:
        groups.append(
            {
                "param": "installation",
                "label": "نوع نصب",
                "selected": request.GET.get("installation", ""),
                "options": installation_options,
            }
        )

    return groups


def paginated_context(request, queryset, per_page=PER_PAGE):
    paginator = Paginator(queryset, per_page)
    page_obj = paginator.get_page(request.GET.get("page"))
    return {
        "paginator": paginator,
        "page_obj": page_obj,
        "page_range": paginator.get_elided_page_range(
            page_obj.number, on_each_side=1, on_ends=1
        ),
        "products": page_obj.object_list,
    }


def root_categories_data():
    """
    داده واقعی دسته‌های اصلی از دیتابیس برای کارت‌های دسته:
    نام، زیرشاخه‌ها، لینک و تصویر یکی از محصولات همان دسته (بدون نمایش تعداد).
    """
    base_qs = Product.objects.filter(is_active=True).select_related("category")
    items = []
    for cat in Category.objects.filter(parent__isnull=True).order_by("order", "id"):
        cat_products = in_category(base_qs, cat)
        cover = (
            cat_products.exclude(image__isnull=True)
            .exclude(image="")
            .order_by("id")
            .first()
        )
        children = list(cat.children.all().order_by("order", "id"))
        image_url = ""
        custom_rel = CATEGORY_CARD_IMAGES.get(cat.slug)
        if custom_rel and find_static(custom_rel):
            image_url = versioned_static(custom_rel)
        elif cover and cover.image:
            try:
                image_url = cover.image.url
            except ValueError:
                image_url = ""
        children_summary = " • ".join(c.name for c in children[:3])
        if len(children) > 3:
            children_summary += " • …"
        items.append(
            {
                "category": cat,
                "image_url": image_url,
                "children": children,
                "children_summary": children_summary,
            }
        )
    return items


def home(request):
    context = {
        "category_items": root_categories_data(),
        "factory_image_url": factory_image_url(),
        "family_cards": FAMILIES,
    }
    return render(request, "catalog/home.html", context)


def product_families(request):
    """صفحه اختصاصی معرفی کامل ویژگی‌های هر خانواده محصول (متن کامل فایل features)."""
    families = []
    for fam in FAMILIES:
        extra_items = [
            part.strip().rstrip(".")
            for part in fam["extra"].split("؛")
            if part.strip()
        ]
        item = dict(fam)
        item["extra_items"] = extra_items
        families.append(item)
    return render(request, "catalog/families.html", {"families": families})


def about(request):
    context = {
        "category_items": root_categories_data(),
        "factory_image_url": factory_image_url(),
    }
    return render(request, "catalog/about.html", context)


def contact(request):
    context = {
        "phones": CONTACT_PHONES,
    }
    return render(request, "catalog/contact.html", context)


def product_list(request):
    base_qs = Product.objects.filter(is_active=True).select_related(
        "category__parent__parent"
    )
    products_qs = base_qs.order_by("title", "id")

    context = {
        "category_items": root_categories_data(),
        **paginated_context(request, products_qs),
    }
    return render(request, "catalog/product_list.html", context)


def product_detail(request, category_slug, product_slug):
    category = get_object_or_404(
        Category.objects.select_related("parent__parent__parent"), slug=category_slug
    )
    product = get_object_or_404(
        Product.objects.select_related("category__parent__parent").prefetch_related(
            "features"
        ),
        slug=product_slug,
        category=category,
        is_active=True,
    )

    related_base = (
        Product.objects.filter(is_active=True)
        .exclude(pk=product.pk)
        .select_related("category__parent__parent")
    )
    related = list(related_base.filter(category=category).order_by("id")[:4])
    if len(related) < 4:
        root = category_breadcrumbs(category)[0]
        excluded_ids = [p.pk for p in related] + [product.pk]
        extra = list(
            in_category(related_base, root)
            .exclude(pk__in=excluded_ids)
            .order_by("id")[: 4 - len(related)]
        )
        related.extend(extra)

    context = {
        "product": product,
        "category": category,
        "breadcrumbs": category_breadcrumbs(category),
        "related_products": related,
    }
    return render(request, "catalog/product_detail.html", context)


def product_category(request, category_slug):
    category = get_object_or_404(
        Category.objects.select_related("parent__parent__parent"), slug=category_slug
    )
    breadcrumbs = category_breadcrumbs(category)
    root = breadcrumbs[0]
    if category.parent_id:
        siblings = category.parent.children.all()
    else:
        siblings = Category.objects.filter(parent__isnull=True)

    base_qs = in_category(
        Product.objects.filter(is_active=True).select_related(
            "category__parent__parent"
        ),
        category,
    )
    filter_groups = build_filter_groups(request, category, base_qs)
    products_qs = apply_filters(request, base_qs).order_by("title", "id")

    context = {
        "category": category,
        "root": root,
        "breadcrumbs": breadcrumbs,
        "siblings": siblings,
        "filter_groups": filter_groups,
        "has_filters": any(group["selected"] for group in filter_groups),
        **paginated_context(request, products_qs),
    }
    return render(request, "catalog/category.html", context)
