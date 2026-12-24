from django.urls import path
from .views import product_list , home ,product_detail , product_category

urlpatterns = [
    path('', home , name="home"),
    path('products/', product_list , name='product_list' ),
    path('products/<slug:category_slug>/', product_category, name='product_category'),
    path('products/<slug:category_slug>/<slug:product_slug>/', product_detail, name='product_detail'),
]

