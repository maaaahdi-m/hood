# Create your views here.
from django.shortcuts import render
from .models import Product , Category

from django.shortcuts import get_object_or_404, render

def product_list(request):
    products = Product.objects.filter(is_active=True)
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
    products = Product.objects.filter(category=category, is_active=True)
    return render(request, "catalog/category.html", {
        "category": category,
        "children": children,
        "products": products,
    })