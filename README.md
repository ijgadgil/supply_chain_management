# Supply Chain Management System

A full-stack supply chain management platform built with Django, featuring real-time order and shipment tracking and machine learning-based demand forecasting.

## Overview

This application models a supply chain workflow between retailers and suppliers, covering inventory management, order placement and fulfillment, live shipment tracking, and predictive demand forecasting. It was built to explore how a traditional Django application can be extended with real-time, event-driven features and a machine learning forecasting pipeline.

## Key Features

**Order Management**
Retailers can place orders with suppliers. Each order tracks its status (pending, confirmed, shipped, delivered, etc.) with a full status history log, and order confirmations are sent automatically via email.

**Real-Time Shipment Tracking**
Shipment status and location updates are pushed to connected clients instantly, without a page refresh. This is implemented using Django Channels with Redis as the channel layer backend, and served through an ASGI server (Daphne) instead of the standard Django development server, since WebSocket connections require a persistent connection that the standard WSGI stack cannot support.

**Demand Forecasting**
Historical demand data is used to train a machine learning model that predicts future product demand. The final model uses XGBoost, selected after evaluation against a Graph Neural Network (PyTorch Geometric) approach that was explored but not adopted, as XGBoost produced more reliable and stable results for this dataset. On the current dataset (30 days of history across 40 products), the model achieves an RMSE of 24.18 and MAE of 20.25, with an R² of -0.14. The negative R² indicates the model does not yet outperform a naive average-based baseline, which is expected given the limited size of the training window. Expanding the historical dataset is the primary planned improvement to address this (see Future Improvements).

**User Accounts and Roles**
Custom user model distinguishing between retailer and supplier accounts, with role-based access to relevant order and inventory views.

**Inventory Management**
Product and stock tracking to support order placement and fulfillment.

## Tech Stack

| Layer | Technology |
|---|---|
| Backend framework | Django |
| Real-time layer | Django Channels, Redis |
| ASGI server | Daphne |
| Machine learning | XGBoost, scikit-learn, pandas |
| Database | SQLite (development) |
| Email | Django SMTP backend (Gmail) |
| Configuration | python-decouple (environment-based secrets) |

## Project Structure

```
supplychain_management/
├── accounts/            # Custom user model, authentication, role handling
├── inventory/            # Product and stock management
├── order/                 # Order placement, status tracking, order history
├── demand_forecast/     # Demand history models and forecasting pipeline
├── shipment_tracking/    # Real-time shipment updates via WebSocket consumers
├── supplychain_management/  # Project settings, ASGI/WSGI entry points, routing
└── manage.py
```

## Architecture Notes

**Why ASGI instead of the standard Django server**
The application defines WebSocket routing (`shipment_tracking/consumers.py`, `supplychain_management/routing.py`) to support real-time shipment updates. Standard Django (`runserver`, WSGI) can only handle a single request-response cycle per connection and has no mechanism for keeping a connection open for server-to-client push updates. The project is therefore run through Daphne, an ASGI server, which supports both regular HTTP requests and persistent WebSocket connections through a single application entry point.

**Why XGBoost over a GNN for demand forecasting**
A Graph Neural Network approach was implemented to model demand propagation across related products in the supply chain graph. In practice, the GNN training was unstable and did not converge to usable accuracy on the available dataset size. XGBoost was trained on the same feature set and produced more stable training behavior, and was adopted as the model used in the running application. Both approaches are currently constrained by the size of the available historical dataset (see Model Performance and Future Improvements).

## Setup

**1. Clone the repository and create a virtual environment**
```bash
git clone <repository-url>
cd supplychain_management
python -m venv venv
venv\Scripts\activate       # Windows
source venv/bin/activate    # macOS/Linux
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Configure environment variables**
Create a `.env` file in the project root with:
```
SECRET_KEY=your-django-secret-key
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-gmail-app-password
```

**4. Run database migrations**
```bash
python manage.py migrate
```

**5. Start Redis**
Redis must be running on `localhost:6379` for real-time features to function.
```bash
redis-server
```

**6. Run the application with Daphne**
```bash
daphne supplychain_management.asgi:application
```

The application will be available at `http://127.0.0.1:8000/`.

**7. (Optional) Train the demand forecasting model**
```bash
python train_xgboost_demand.py
```

## Future Improvements

- Expand the demand history dataset beyond the current 30-day window to improve forecasting model accuracy and enable more reliable lag and rolling-average features
- Migrate configuration fully to environment-based settings for production deployment
- Add automated tests for order status transitions and WebSocket consumers
- Containerize the application (Docker) for consistent local and deployment environments
- Expand the forecasting pipeline with model versioning and periodic retraining
