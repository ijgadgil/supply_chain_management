# accounts/forms.py
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import User


class AdminUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'role')


class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'role')


# Public registration form (anonymous users cannot assign roles)
class PublicRegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email')  # Role not present here; defaults to RETAILER

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.RETAILER  # Force role to retailer on public registration
        if commit:
            user.save()
        return user
