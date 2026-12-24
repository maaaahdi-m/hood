from django.contrib import admin
from .models import Product, ProductFeature , Category


class ProductFeatureInline(admin.TabularInline):
    model = ProductFeature
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["title", "model_number", "is_active", 'category']
    list_filter = [ "installation_type", "is_active" , "category"]
    search_fields = ["title", "model_number"]
    inlines = [ProductFeatureInline]

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "parent", "slug", "order"]
    list_filter = ["parent"]