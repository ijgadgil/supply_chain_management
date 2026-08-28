from django.urls import path
from . import views

app_name = 'shipment_tracking'

urlpatterns = [
    path('list/', views.shipment_list, name='shipment_list'),
    path('<int:shipment_id>/', views.shipment_detail, name='shipment_detail'),
    path('<int:shipment_id>/update/', views.add_shipment_update, name='add_shipment_update'),
]
