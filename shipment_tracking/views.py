from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Shipment, ShipmentUpdate
from .forms import ShipmentUpdateForm
from utils.decorators import role_required  # Your role decorator
import requests

# Import broadcast function
from shipment_tracking.broadcast import broadcast_shipment_update


def geocode_location(location_name):
    """
    Geocode a location name to latitude and longitude using OpenStreetMap Nominatim API.
    """
    url = 'https://nominatim.openstreetmap.org/search'
    params = {
        'q': location_name,
        'format': 'json',
        'limit': 1
    }
    headers = {
        'User-Agent': 'shipment_tracking/1.0 (ijgadgil@gmail.com)'
    }
    response = requests.get(url, params=params, headers=headers)
    data = response.json()
    if data:
        lat = float(data[0]['lat'])
        lon = float(data[0]['lon'])
        return lat, lon
    return None, None


@login_required
@role_required(['supplier', 'retailer', 'admin'])
def shipment_detail(request, shipment_id):
    """
    Display the details of a single shipment along with its updates.
    """
    shipment = get_object_or_404(Shipment, id=shipment_id)
    updates = shipment.updates.all()
    form = ShipmentUpdateForm()
    return render(request, 'shipment_tracking/shipment_detail.html', {
        'shipment': shipment,
        'updates': updates,
        'form': form,
    })


@login_required
@role_required(['supplier', 'admin'])
def add_shipment_update(request, shipment_id):
    """
    Add a new shipment update (status, location, notes) for a shipment.
    """
    shipment = get_object_or_404(Shipment, id=shipment_id)

    if request.method == 'POST':
        form = ShipmentUpdateForm(request.POST)
        if form.is_valid():
            update = form.save(commit=False)
            update.shipment = shipment

            # Geocode location if provided
            if update.location:
                lat, lon = geocode_location(update.location)
                update.latitude = lat
                update.longitude = lon

            # Update shipment's current status
            shipment.current_status = update.status

            # Save update and shipment
            update.save()
            shipment.save()

            # Broadcast update to WebSocket consumers
            broadcast_shipment_update(update)

            messages.success(request, 'Shipment update added successfully.')
            return redirect('shipment_tracking:shipment_detail', shipment_id=shipment.id)
        else:
            messages.error(request, 'Please correct the errors below.')

    else:
        form = ShipmentUpdateForm()

    updates = shipment.updates.all()
    return render(request, 'shipment_tracking/shipment_detail.html', {
        'shipment': shipment,
        'updates': updates,
        'form': form,
    })


@login_required
@role_required(['admin', 'supplier', 'retailer'])
def shipment_list(request):
    """
    Display shipments based on user role:
    - Admin: all shipments
    - Supplier: shipments for orders they supply
    - Retailer: shipments for orders they placed
    """
    user = request.user

    if user.role == 'admin':
        shipments = Shipment.objects.all().order_by('-created_at')

    elif user.role == 'supplier':
        shipments = Shipment.objects.filter(
            order__supplier=user
        ).order_by('-created_at')

    elif user.role == 'retailer':
        shipments = Shipment.objects.filter(
            order__retailer=user
        ).order_by('-created_at')

    else:
        shipments = Shipment.objects.none()

    return render(request, 'shipment_tracking/shipment_list.html', {
        'shipments': shipments,
    })