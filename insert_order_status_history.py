import os
import django
import random
from datetime import datetime, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'supplychain_management.settings')  # Replace if needed
django.setup()

from order.models import Order, OrderStatusHistory
from accounts.models import User

orders = Order.objects.all()
users = list(User.objects.all())  # Possible users who can update status

status_flow = ['pending', 'confirmed', 'shipped', 'delivered']

status_history_to_create = []

for order in orders:
    # Simulate random status transitions up to delivered or cancelled
    current_status = 'pending'
    previous_status = None
    update_date = order.created_at

    while current_status not in ['delivered', 'cancelled']:
        # Choose next status in flow or randomly cancel
        if current_status == 'pending':
            possible_next = ['confirmed', 'cancelled']
        elif current_status == 'confirmed':
            possible_next = ['shipped', 'cancelled']
        elif current_status == 'shipped':
            possible_next = ['delivered', 'cancelled']
        else:
            break

        new_status = random.choice(possible_next)

        # Randomly pick a user to update status
        updated_by = random.choice(users)

        # Increment update date by 1-3 days
        update_date += timedelta(days=random.randint(1, 3))

        history = OrderStatusHistory(
            order=order,
            previous_status=current_status,
            new_status=new_status,
            updated_by=updated_by,
            timestamp=update_date
        )
        status_history_to_create.append(history)

        if new_status == 'cancelled' or new_status == 'delivered':
            break

        current_status = new_status

OrderStatusHistory.objects.bulk_create(status_history_to_create)

print(f'Inserted {len(status_history_to_create)} order status history records successfully.')
