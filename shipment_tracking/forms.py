from django import forms
from .models import ShipmentUpdate

class ShipmentUpdateForm(forms.ModelForm):
    class Meta:
        model = ShipmentUpdate
        fields = ['status', 'location', 'notes']
        widgets = {
            'status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter status'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter location (optional)'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Additional notes'}),
        }
        labels = {
            'status': 'Status',
            'location': 'Location',
            'notes': 'Notes',
        }
