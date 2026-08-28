from django.http import JsonResponse
from demand_forecast.models import DemandHistory
from datetime import datetime, timedelta
import pandas as pd
from .utils import predict_demand

def forecast_api(request, product_id):
    """
    API to provide demand forecast for a product for a given date (default next day).
    Accepts an optional 'date' query param (YYYY-MM-DD).
    """
    try:
        today = datetime.today().date()
        forecast_date_str = request.GET.get('date')
        if forecast_date_str:
            forecast_date = datetime.strptime(forecast_date_str, '%Y-%m-%d').date()
        else:
            forecast_date = today + timedelta(days=1)  # default next day

        # Fetch demand history for the product sorted by date
        history_qs = DemandHistory.objects.filter(product_id=product_id).order_by('date')

        # Check if sufficient data exists for forecasting
        if history_qs.count() < 7:
            return JsonResponse({'error': 'Insufficient data for forecasting'}, status=400)

        # Convert queryset to DataFrame
        history_df = pd.DataFrame(list(history_qs.values('date', 'quantity')))

        # Predict demand
        forecast_qty = predict_demand(history_df, forecast_date)

        # Explicitly cast forecast to float
        forecast_qty = float(forecast_qty)

        # Return forecast
        return JsonResponse({
            'product_id': product_id,
            'forecast_date': str(forecast_date),
            'forecast_quantity': round(forecast_qty, 2),
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
