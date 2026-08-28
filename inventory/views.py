from django.shortcuts import render, redirect, get_object_or_404
from .models import Supplier, Product, Inventory
from .forms import SupplierForm, ProductForm, InventoryForm
from django.contrib.auth.decorators import login_required
from accounts.views import role_required

@login_required
@role_required(['admin', 'supplier'])
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save()
            Inventory.objects.create(product=product, quantity=0)
            return redirect('inventory:inventory_list')
    else:
        form = ProductForm()
    return render(request, 'inventory/add_product.html', {'form': form})

@login_required
@role_required(['admin', 'supplier', 'retailer'])
def inventory_list(request):
    inventories = Inventory.objects.select_related('product').all()
    return render(request, 'inventory/inventory_list.html', {'inventories': inventories})

@login_required
@role_required(['admin', 'supplier'])
def update_inventory(request, pk):
    inventory = get_object_or_404(Inventory, pk=pk)
    if request.method == 'POST':
        form = InventoryForm(request.POST, instance=inventory)
        if form.is_valid():
            form.save()
            return redirect('inventory:inventory_list')
    else:
        form = InventoryForm(instance=inventory)
    return render(request, 'inventory/update_inventory.html', {'form': form, 'inventory': inventory})

# Create your views here.
