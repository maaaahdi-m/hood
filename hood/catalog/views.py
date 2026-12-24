# Create your views here.
from django.shortcuts import render
from .models import Product , Category
from django.db.models import Q

from django.shortcuts import get_object_or_404, render

def in_category(queryset, category):
    """محصولات خود دسته + فرزندها + نوه‌ها (تجمیع زیرشاخه‌ها)"""
    return queryset.filter(
        Q(category=category)
        | Q(category__parent=category)
        | Q(category__parent__parent=category)
    )


def apply_filters(request, queryset):
    """فیلترهای یکپارچه‌ی همه‌ی خانواده‌ها از روی Query String"""
    series_map = {"plus": "hobs-steel-plus", "max": "hobs-glass-max"}
    series = request.GET.get("series")
    if series in series_map:
        queryset = queryset.filter(category__slug=series_map[series])

    burners = request.GET.get("burners")
    if burners:
        try:
            queryset = queryset.filter(burner_count=int(burners))
        except ValueError:
            pass  # مقدار نامعتبر = نادیده بگیر، کرش نکن

    installation = request.GET.get("installation")
    if installation in ["undermount", "topmount"]:
        queryset = queryset.filter(installation_type=installation)

    q = request.GET.get("q", "").strip()
    if q:
        queryset = queryset.filter(
            Q(title__icontains=q) | Q(model_number__icontains=q)
        )
    return queryset


def product_list(request):
    products = Product.objects.filter(is_active=True).select_related("category")
    category_slug = request.GET.get("category")
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = in_category(products, category)
    products = apply_filters(request, products)
    return render(request, "catalog/product_list.html", {"products": products})

def home(request):
    return render(request, "catalog/home.html")




def product_detail(request, category_slug, product_slug):
    category = get_object_or_404(Category, slug=category_slug)
    product = get_object_or_404(
        Product, slug=product_slug, category=category, is_active=True
    )
    return render(request, "catalog/product_detail.html", {
        "product": product,
        "category": category,
    })

def product_category(request, category_slug):
    category = get_object_or_404(Category, slug=category_slug)
    children = category.children.all()
    products = apply_filters(
        request,
        in_category(
            Product.objects.filter(is_active=True).select_related("category"),
            category,
        ),
    )
    
    return render(request, "catalog/category.html", {
        "category": category,
        "children": children,
        "products": products,
    })