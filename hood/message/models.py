from django.db import models


class Product(models.Model):
    class ProductType(models.TextChoices):
        SINK = "sink", "سینک"
        HOOD = "hood", "هود"
        OVEN = "oven", "فر"
        GAS = "gas", "گاز"

    class InstallationType(models.TextChoices):
        UNDERMOUNT = "undermount", "توکار"
        TOPMOUNT = "topmount", "روکار"

    title = models.CharField("نام محصول/مدل", max_length=200)
    model_number = models.CharField("شماره مدل", max_length=80, db_index=True)

    product_type = models.CharField(
        "نوع محصول",
        max_length=20,
        choices=ProductType.choices,
        db_index=True,
    )

    installation_type = models.CharField(
        "نوع نصب",
        max_length=20,
        choices=InstallationType.choices,
        blank=True,
    )

    dimensions = models.CharField("ابعاد/سایز", max_length=100, blank=True)
    year_made = models.PositiveSmallIntegerField("سال ساخت")

    description = models.TextField("توضیحات", blank=True)

    image = models.ImageField("عکس محصول", upload_to="products/", blank=True, null=True)

    # فقط برای سینک (فعلاً به صورت اختیاری)
    basin_count = models.CharField("تعداد لگن", max_length=30, blank=True)
    thickness = models.CharField("ضخامت", max_length=30, blank=True)

    is_active = models.BooleanField("فعال/قابل نمایش", default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["title"]

    def __str__(self) -> str:
        return f"{self.title} ({self.model_number})"


class ProductFeature(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="features",
    )
    text = models.CharField("ویژگی", max_length=300)
    order = models.PositiveSmallIntegerField("ترتیب", default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self) -> str:
        return self.text