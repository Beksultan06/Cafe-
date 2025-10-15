# app/cafe/management/commands/run_bot.py
from django.core.management.base import BaseCommand
from aiogram import Bot, Dispatcher, types
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.filters import Command
from dotenv import load_dotenv
import os
import asyncio
from asgiref.sync import sync_to_async
from app.cafe.models import Order, TelegramUser  # Модель TelegramUser добавь, как я показывал

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

# ---------------------------
# Работа с базой
# ---------------------------

@sync_to_async
def get_last_orders(n=5):
    return list(Order.objects.order_by("-created_at")[:n])

@sync_to_async
def get_dishes_names(order):
    return ", ".join(d.name for d in order.dishes.all())

@sync_to_async
def get_total_price(order):
    return sum(d.price for d in order.dishes.all())

@sync_to_async
def save_user(chat_id, first_name, last_name, username):
    TelegramUser.objects.get_or_create(
        chat_id=chat_id,
        defaults={
            "first_name": first_name,
            "last_name": last_name,
            "username": username
        }
    )

@sync_to_async
def get_all_users_chat_ids():
    return list(TelegramUser.objects.values_list("chat_id", flat=True))

# ---------------------------
# Обработчик /start
# ---------------------------
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    chat_id = message.chat.id
    first_name = message.from_user.first_name
    last_name = message.from_user.last_name
    username = message.from_user.username
    await save_user(chat_id, first_name, last_name, username)
    await message.answer("Привет! Теперь ты будешь получать уведомления о новых заказах.")

# ---------------------------
# Отправка уведомлений
# ---------------------------
async def send_order_notification(order):
    dishes = await get_dishes_names(order)
    total = await get_total_price(order)
    text = (
        f"🍽 <b>Новый заказ!</b>\n"
        f"👤 {order.name}\n"
        f"📞 {order.phone}\n"
        f"🥘 {dishes}\n"
        f"💰 <b>Сумма:</b> {total} сом"
    )
    chat_ids = await get_all_users_chat_ids()
    for chat_id in chat_ids:
        try:
            await bot.send_message(chat_id=chat_id, text=text)
        except Exception as e:
            print(f"Не удалось отправить сообщение {chat_id}: {e}")

# ---------------------------
# Команда Django
# ---------------------------
class Command(BaseCommand):
    help = "Запуск Telegram-бота и отправка уведомлений о новых заказах"

    def handle(self, *args, **options):
        async def main():
            # Запуск диспетчера в фоне
            from aiogram import F
            import asyncio

            # Проверяем новые заказы
            orders = await get_last_orders()
            for order in orders:
                await send_order_notification(order)

            # Можно включить polling для обработки /start
            try:
                await dp.start_polling(bot)
            finally:
                await bot.close()

        asyncio.run(main())
        self.stdout.write(self.style.SUCCESS("Бот запущен и уведомления отправлены!"))
