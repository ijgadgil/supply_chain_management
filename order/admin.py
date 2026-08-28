from django.contrib import admin
from .models import Order, OrderItem, OrderStatusHistory

class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    readonly_fields = ('previous_status', 'new_status', 'updated_by', 'timestamp')

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'retailer', 'supplier', 'status', 'created_at', 'updated_at')
    list_filter = ('status', 'created_at')
    search_fields = ('retailer__username', 'supplier__username')
    inlines = [OrderItemInline, OrderStatusHistoryInline]

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'quantity')
    search_fields = ('product__name',)

@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ('order', 'previous_status', 'new_status', 'updated_by', 'timestamp')
    search_fields = ('order__id', 'previous_status', 'new_status', 'updated_by__username')
    readonly_fields = ('previous_status', 'new_status', 'updated_by', 'timestamp')
