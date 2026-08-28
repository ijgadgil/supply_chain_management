from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),

    # Redirect after login based on role
    path('dashboard/', views.dashboard_redirect, name='dashboard_redirect'),

    # Protected dashboard URLs
    path('supplier/', views.supplier_dashboard, name='supplier_dashboard'),
    path('retailer/', views.retailer_dashboard, name='retailer_dashboard'),
]
