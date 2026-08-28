from django.db import models
# accounts/models.py
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ADMIN = 'admin'
    SUPPLIER = 'supplier'
    RETAILER = 'retailer'
    DELIVERY = 'delivery'

    ROLE_CHOICES = [
        (ADMIN, 'Admin'),
        (SUPPLIER, 'Supplier'),
        (RETAILER, 'Retailer'),
        (DELIVERY, 'Delivery Manager'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=RETAILER)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    def is_admin(self):
        return self.is_superuser or self.role == self.ADMIN

# Create your models here.
