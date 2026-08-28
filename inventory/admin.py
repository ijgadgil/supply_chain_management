from django.contrib import admin
from .models import Supplier, Product, Inventory


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'contact_email', 'phone')  # Added 'user'
    search_fields = ('name', 'contact_email')
    fields = ('user', 'name', 'contact_email', 'phone')  # Make user editable in form


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'sku', 'supplier', 'price', 'reorder_level',
        'active', 'category', 'promotion', 'launch_date'
    )
    list_filter = ('active', 'supplier', 'category', 'promotion')
    search_fields = ('name', 'sku', 'category')


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ('product', 'quantity', 'last_updated')
    search_fields = ('product__name',)
