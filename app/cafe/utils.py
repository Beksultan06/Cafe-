from datetime import date, timedelta
from django.db.models import Sum, Count
from .models import Order

def get_daily_report():
    today = date.today()
    orders = Order.objects.filter(created_at__date=today)
    total_orders = orders.count()
    total_income = sum(o.total_price() for o in orders)
    return {
        "date": today,
        "orders": total_orders,
        "income": total_income
    }

def get_weekly_report():
    today = date.today()
    start_week = today - timedelta(days=today.weekday())
    orders = Order.objects.filter(created_at__date__gte=start_week)
    total_orders = orders.count()
    total_income = sum(o.total_price() for o in orders)
    return {
        "start_date": start_week,
        "end_date": today,
        "orders": total_orders,
        "income": total_income
    }

def get_monthly_report():
    today = date.today()
    start_month = today.replace(day=1)
    orders = Order.objects.filter(created_at__date__gte=start_month)
    total_orders = orders.count()
    total_income = sum(o.total_price() for o in orders)
    return {
        "month": today.strftime("%B %Y"),
        "orders": total_orders,
        "income": total_income
    }
