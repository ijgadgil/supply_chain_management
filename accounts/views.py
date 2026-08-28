# accounts/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.http import HttpResponseForbidden
from functools import wraps

from .forms import PublicRegistrationForm


def register(request):
    """
    Public registration: creates non-admin users with default role RETAILER.
    """
    if request.method == 'POST':
        form = PublicRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()  # role is set to RETAILER automatically
            login(request, user)
            return redirect('dashboard_redirect')
    else:
        form = PublicRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})


class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'


class CustomLogoutView(LogoutView):
    next_page = 'login'


def role_required(allowed_roles):
    """
    Decorator to restrict access based on user roles.
    Usage:
        @role_required('supplier') or @role_required(['supplier', 'admin'])
    """
    if isinstance(allowed_roles, str):
        allowed = [allowed_roles]
    else:
        allowed = list(allowed_roles)

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if request.user.is_superuser or request.user.role in allowed:
                return view_func(request, *args, **kwargs)
            return HttpResponseForbidden("You don't have permission to view this page.")
        return _wrapped
    return decorator


@login_required
def dashboard_redirect(request):
    user = request.user
    if user.role == 'retailer':
        return redirect('retailer_dashboard')
    elif user.role == 'supplier' or user.role == 'admin':
        return redirect('supplier_dashboard')
    elif user.role == 'delivery':
        # You can create a delivery dashboard if required
        return redirect('home')
    else:
        return redirect('home')


@login_required
@role_required(['supplier', 'admin'])
def supplier_dashboard(request):
    return render(request, 'accounts/supplier_dashboard.html')


@login_required
@role_required('retailer')
def retailer_dashboard(request):
    return render(request, 'accounts/retailer_dashboard.html')
