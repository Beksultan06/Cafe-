# signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Order
from .bot import send_order_notification_sync  # синхронная версия

@receiver(post_save, sender=Order)
def order_created(sender, instance, created, **kwargs):
    if created:
        # запустим в отдельном потоке синхронно
        import threading
        threading.Thread(target=send_order_notification_sync, args=(instance,)).start()
