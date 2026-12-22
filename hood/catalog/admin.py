from django.contrib import admin
from .models import Product, ProductFeature


class ProductFeatureInline(admin.TabularInline):
    model = ProductFeature
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["title", "model_number", "product_type", "is_active"]
    list_filter = ["product_type", "installation_type", "is_active"]
    search_fields = ["title", "model_number"]
    inlines = [ProductFeatureInline]
