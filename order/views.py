from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from .models import Order, OrderStatusHistory
from .forms import OrderForm, OrderItemFormSet
from utils.decorators import role_required
from django.core.mail import send_mail
from django.conf import settings


@login_required
@role_required('retailer')  # restrict to retailers only
def create_order(request):
    if request.method == 'POST':
        order_form = OrderForm(request.POST)
        formset = OrderItemFormSet(request.POST)
        if order_form.is_valid() and formset.is_valid():
            order = order_form.save(commit=False)
            order.retailer = request.user

            try:
                first_product = formset.cleaned_data[0].get('product')
            except (IndexError, KeyError):
                first_product = None

            if first_product and first_product.supplier and hasattr(first_product.supplier, 'user'):
                order.supplier = first_product.supplier.user
            else:
                return HttpResponseForbidden("Order supplier not found or invalid.")

            order.save()
            formset.instance = order
            formset.save()

            # Send email notification to supplier
            subject = f"New Order #{order.id} Received"
            message = (
                f"Dear {order.supplier.get_full_name() or order.supplier.username},\n\n"
                f"You have received a new order (Order ID: {order.id}) from retailer "
                f"{order.retailer.get_full_name() or order.retailer.username}.\n"
                "Please log in to your dashboard to view and process the order.\n\nThank you."
            )

            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [order.supplier.email],
                fail_silently=False,
            )

            return redirect('order:order_list')
    else:
        order_form = OrderForm()
        formset = OrderItemFormSet()
    return render(
        request,
        'order/create_order.html',
        {'order_form': order_form, 'formset': formset},
    )


@login_required
def order_list(request):
    user = request.user

    if user.role == 'retailer':
        orders = Order.objects.filter(retailer=user).order_by('-created_at')
    elif user.role == 'supplier':
        orders = Order.objects.filter(supplier=user).order_by('-created_at')
    elif user.role == 'admin':
        orders = Order.objects.all().order_by('-created_at')
    else:
        orders = Order.objects.none()

    return render(request, 'order/order_list.html', {'orders': orders})


@login_required
@role_required(['supplier', 'admin'])
def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status and new_status != order.status:
            previous_status = order.status
            order.status = new_status
            order.save()

            # Log the status change in history
            OrderStatusHistory.objects.create(
                order=order,
                previous_status=previous_status,
                new_status=new_status,
                updated_by=request.user
            )

            # Send email notification to retailer about status update
            subject = f"Order #{order.id} Status Updated"
            message = (
                f"Dear {order.retailer.get_full_name() or order.retailer.username},\n\n"
                f"The status of your order #{order.id} has been updated to: {new_status}.\n\n"
                "Thank you for using our platform."
            )
            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [order.retailer.email], fail_silently=True)

        return redirect('order:order_list')  # Or any other redirect view

    return render(request, 'order/update_order_status.html', {'order': order})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    # Permission: check user IDs to avoid mismatch problems
    if not (request.user.id == order.retailer_id or request.user.id == order.supplier_id or request.user.role == 'admin'):
        return HttpResponseForbidden("You do not have permission to view this order.")

    return render(request, 'order/order_detail.html', {'order': order})
