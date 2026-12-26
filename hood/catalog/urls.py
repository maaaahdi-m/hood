from django.urls import path

from .views import (
    about,
    contact,
    home,
    product_category,
    product_detail,
    product_families,
    product_list,
)

urlpatterns = [
    path("", home, name="home"),
    path("about/", about, name="about"),
    path("contact/", contact, name="contact"),
    path("families/", product_families, name="product_families"),
    path("products/", product_list, name="product_list"),
    path("products/<slug:category_slug>/", product_category, name="product_category"),
    path(
        "products/<slug:category_slug>/<slug:product_slug>/",
        product_detail,
        name="product_detail",
    ),
]
