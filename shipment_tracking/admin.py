from django.contrib import admin
from .models import Shipment, ShipmentUpdate

@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = ('tracking_number', 'order', 'carrier', 'estimated_delivery', 'current_status', 'created_at')
    list_filter = ('carrier', 'current_status', 'estimated_delivery')
    search_fields = ('tracking_number', 'order__id', 'carrier')
    readonly_fields = ('created_at',)

@admin.register(ShipmentUpdate)
class ShipmentUpdateAdmin(admin.ModelAdmin):
    list_display = ('shipment', 'timestamp', 'status', 'location', 'latitude', 'longitude')
    list_filter = ('status',)
    search_fields = ('shipment__tracking_number', 'location')
