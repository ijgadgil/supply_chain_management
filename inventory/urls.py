from django.urls import path
from . import views
app_name='inventory'
urlpatterns = [
    path('products/add/', views.add_product, name='add_product'),
    path('inventory/', views.inventory_list, name='inventory_list'),
    path('inventory/update/<int:pk>/', views.update_inventory, name='update_inventory'),
]
