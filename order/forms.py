from django import forms
from .models import Order, OrderItem

class OrderItemForm(forms.ModelForm):
    class Meta:
        model = OrderItem
        fields = ['product', 'quantity']

class BaseOrderItemFormSet(forms.BaseInlineFormSet):
    def clean(self):
        super().clean()
        # Validation if needed

OrderItemFormSet = forms.inlineformset_factory(
    Order, OrderItem, form=OrderItemForm,
    formset=BaseOrderItemFormSet, extra=1, can_delete=True
)

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = []  # No fields here, as we're setting retailer and supplier programmatically
