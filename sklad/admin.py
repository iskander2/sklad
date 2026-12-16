from django.contrib import admin
from .models import Product
from .models import StockMovement
# Register your models here.


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name',
        'units_per_pack',
        'created_at',
    )

    search_fields = ('name',)

@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ("id", "variant", "movement_type", "quantity", "created_at")

    list_filter = ('movement_type', 'created_at')
    search_fields = ('variant__product__name',)