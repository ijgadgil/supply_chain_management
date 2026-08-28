from django.urls import path
from .views import forecast_api

urlpatterns = [
    path('<int:product_id>/', forecast_api, name='forecast_api'),
]
