# Create your views here.
from django.shortcuts import render
from .models import Product

def product_list(request):
    products = Product.objects.filter(is_active=True)
    return render(request, "catalog/product_list.html", {"products": products})