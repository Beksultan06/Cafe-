# bot.py
from asgiref.sync import sync_to_async
from app.cafe.models import Order, TelegramUser
from aiogram import Bot
import os

BOT_TOKEN = os.getenv("BOT_TOKEN")
bot = Bot(token=BOT_TOKEN)

def send_order_notification_sync(order):
    # Получаем пользователей синхронно
    users = TelegramUser.objects.all()
    dishes = ", ".join(d.name for d in order.dishes.all())
    total = sum(d.price for d in order.dishes.all())

    text = (
        f"🍽 <b>Новый заказ!</b>\n"
        f"👤 {order.name}\n"
        f"📞 {order.phone}\n"
        f"🥘 {dishes}\n"
        f"💰 <b>Сумма:</b> {total} сом"
    )

    for user in users:
        try:
            # Используем bot.loop для асинхронного вызова
            bot.loop.create_task(bot.send_message(chat_id=user.chat_id, text=text))
        except Exception as e:
            print(f"Не удалось отправить сообщение {user.chat_id}: {e}")
