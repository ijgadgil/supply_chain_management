from django.contrib import admin
from .models import DemandForecast
from .models import DemandHistory

admin.site.register(DemandForecast)
admin.site.register(DemandHistory)
