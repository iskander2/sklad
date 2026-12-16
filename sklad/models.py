from django.db import models
from django.conf import settings


class Product(models.Model):

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"

    organization = models.ForeignKey(
        "Organization",
        on_delete=models.CASCADE,
        related_name="products",
        verbose_name="Компания"
    )

    name = models.CharField(
        max_length=200,
        verbose_name="Название товара"
    )

    units_per_pack = models.PositiveSmallIntegerField(
        default=4,
        verbose_name="Штук в упаковке"
    )

    created_at = models.DateField(
        auto_now_add=True,
        verbose_name="Дата добавления"
    )

    @property
    def stock_balance(self):
        return sum(
            variant.stock_balance
            for variant in self.variants.all()
        )

    def __str__(self):
        return self.name


class ProductVariant(models.Model):

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="variants",
        verbose_name="Товар"
    )

    size = models.CharField(
        max_length=50,
        blank=True,
        default="",
        verbose_name="Размер"
    )

    color = models.CharField(
        max_length=50,
        blank=True,
        default="",
        verbose_name="Цвет"
    )

    @property
    def stock_balance(self):
        incoming = self.movements.filter(
            movement_type="in"
        ).aggregate(
            total=models.Sum("quantity")
        )["total"] or 0

        outgoing = self.movements.filter(
            movement_type="out"
        ).aggregate(
            total=models.Sum("quantity")
        )["total"] or 0

        return incoming - outgoing

    def __str__(self):
        details = " — ".join(
            value for value in [self.color, self.size] if value
        )

        if details:
            return f"{self.product.name} — {details}"

        return self.product.name


class StockMovement(models.Model):

    MOVEMENT_TYPES = [
        ("in", "Поступление"),
        ("out", "Продажа"),
    ]

    class Meta:
        verbose_name = "Складская операция"
        verbose_name_plural = "Складские операции"

    variant = models.ForeignKey(
        ProductVariant,
        on_delete=models.PROTECT,
        related_name="movements",
        verbose_name="Вариант товара"
    )

    movement_type = models.CharField(
        max_length=3,
        choices=MOVEMENT_TYPES,
        verbose_name="Тип операции"
    )

    quantity = models.PositiveIntegerField(
        verbose_name="Количество штук"
    )

    packs_count = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="Количество упаковок"
    )

    units_per_pack = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        verbose_name="Штук в упаковке"
    )

    created_at = models.DateField(
        auto_now_add=True,
        verbose_name="Дата операции"
    )

    comment = models.CharField(
        max_length=255,
        blank=True,
        default="",
        verbose_name="Комментарий"
    )

    def __str__(self):
        return (
            f"{self.variant.product.name} — "
            f"{self.variant.get_color_display() if False else self.variant.color} — "
            f"{self.get_movement_type_display()} — "
            f"{self.quantity} шт."
        )


class Organization(models.Model):

    class Meta:
        verbose_name = "Компания"
        verbose_name_plural = "Компании"

    name = models.CharField(
        max_length=200,
        verbose_name="Название компании"
    )

    created_at = models.DateField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )

    def __str__(self):
        return self.name


class Membership(models.Model):

    ROLES = [
        ("owner", "Владелец"),
        ("warehouse", "Кладовщик"),
        ("seller", "Продавец"),
    ]

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "organization"],
                name="unique_user_organization"
            )
        ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="memberships"
    )

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="members"
    )

    role = models.CharField(
        max_length=20,
        choices=ROLES,
        default="seller"
    )

    def __str__(self):
        return f"{self.user.username} — {self.organization.name}"
