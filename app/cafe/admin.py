from django.contrib import admin
from django.template.response import TemplateResponse
from django.urls import path
from .models import Table, Booking, Dish, Order
from .utils import get_daily_report, get_weekly_report, get_monthly_report
from django.db import models


@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ("number", "seats", "is_available")
    list_editable = ("is_available",)
    search_fields = ("number",)
    list_filter = ("is_available",)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "table", "date", "time")
    search_fields = ("name", "phone")
    list_filter = ("date",)


@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    list_display = ("name", "price")
    search_fields = ("name",)

# ✅ добавляем кастомную страницу "Отчёты"
class ReportsAdmin(admin.ModelAdmin):
    change_list_template = "admin/reports.html"
    model = Order

    def get_urls(self):
        urls = super().get_urls()
        my_urls = [
            path("", self.admin_site.admin_view(self.reports_view), name="reports"),
        ]
        return my_urls + urls

    def reports_view(self, request):
        context = dict(
            self.admin_site.each_context(request),
            title="📊 Отчёты кафе",
            daily=get_daily_report(),
            weekly=get_weekly_report(),
            monthly=get_monthly_report(),
        )
        return TemplateResponse(request, "admin/reports.html", context)

class ReportsPlaceholder(models.Model):
    class Meta:
        verbose_name = "📊 Отчёты"
        verbose_name_plural = "📊 Отчёты"
        app_label = "cafe"
        managed = False 


admin.site.register(ReportsPlaceholder, ReportsAdmin)

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "phone", "total_order_price", "created_at")
    list_filter = ("created_at",)

    def total_order_price(self, obj):
        return f"{obj.total_price()} сом"
    total_order_price.short_description = "Общая сумма"


class CafeAdminSite(admin.AdminSite):
    site_header = "Панель управления кафе"
    site_title = "Кафе"
    index_title = "Добро пожаловать в админку кафе"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path("cafe/reportsplaceholder/", self.admin_view(self.reports_view), name="reports"),
        ]
        return custom_urls + urls

    def reports_view(self, request):
        today = timezone.now().date()

        # Дневной отчёт
        daily_orders = Order.objects.filter(created_at__date=today)
        daily_income = sum(o.total_price for o in daily_orders)

        # Недельный отчёт
        start_week = today - timedelta(days=today.weekday())
        end_week = start_week + timedelta(days=6)
        weekly_orders = Order.objects.filter(created_at__date__range=[start_week, end_week])
        weekly_income = sum(o.total_price for o in weekly_orders)

        # Месячный отчёт
        start_month = today.replace(day=1)
        monthly_orders = Order.objects.filter(created_at__date__gte=start_month)
        monthly_income = sum(o.total_price for o in monthly_orders)

        context = {
            **self.each_context(request),
            "title": "Отчёты кафе",
            "dailey": {
                "date": today,
                "orders": daily_orders.count(),
                "income": daily_income,
            },
            "weekey": {
                "start_date": start_week,
                "end_date": end_week,
                "orders": weekly_orders.count(),
                "income": weekly_income,
            },
            "monthy": {
                "month": today.strftime("%B %Y"),
                "orders": monthly_orders.count(),
                "income": monthly_income,
            },
        }

        return TemplateResponse(request, "admin/reports.html", context)


admin_site = CafeAdminSite(name="cafe_admin")
admin_site.register(Order, OrderAdmin)