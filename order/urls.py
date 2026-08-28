from django.urls import path
from . import views

app_name = 'order'

urlpatterns = [
    path('orders/', views.order_list, name='order_list'),
    path('orders/create/', views.create_order, name='create_order'),
    path('orders/update-status/<int:order_id>/', views.update_order_status, name='update_order_status'),
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),  # added order detail url
]
