from django.db import models


class Table(models.Model):
    number = models.PositiveIntegerField(
        unique=True,
        verbose_name="Номер стола"
    )
    seats = models.PositiveIntegerField(
        default=4,
        verbose_name="Количество мест"
    )
    is_available = models.BooleanField(
        default=True,
        verbose_name="Доступен ли стол"
    )

    class Meta:
        verbose_name = "Стол"
        verbose_name_plural = "Столы"

    def __str__(self):
        return f"Стол #{self.number}"


class Booking(models.Model):
    name = models.CharField(
        max_length=100,
        verbose_name="Имя клиента"
    )
    phone = models.CharField(
        max_length=20,
        verbose_name="Номер телефона"
    )
    table = models.ForeignKey(
        Table,
        on_delete=models.CASCADE,
        verbose_name="Стол"
    )
    date = models.DateField(
        verbose_name="Дата бронирования"
    )
    time = models.TimeField(
        verbose_name="Время бронирования"
    )

    class Meta:
        verbose_name = "Бронирование"
        verbose_name_plural = "Бронирования"

    def __str__(self):
        return f"Бронь {self.name} ({self.table})"


class Dish(models.Model):
    name = models.CharField(
        max_length=100,
        verbose_name="Название блюда"
    )
    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        verbose_name="Цена"
    )

    class Meta:
        verbose_name = "Блюдо"
        verbose_name_plural = "Блюда"

    def __str__(self):
        return self.name


class Order(models.Model):
    name = models.CharField(
        max_length=100,
        verbose_name="Имя клиента"
    )
    phone = models.CharField(
        max_length=20,
        verbose_name="Номер телефона"
    )
    dishes = models.ManyToManyField(
        Dish,
        verbose_name="Блюда"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата и время заказа"
    )

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"

    def total_price(self):
        return sum(d.price for d in self.dishes.all())

    def __str__(self):
        return f"Заказ от {self.name}"

class TelegramUser(models.Model):
    chat_id = models.BigIntegerField(unique=True)
    first_name = models.CharField(max_length=255, blank=True, null=True)
    last_name = models.CharField(max_length=255, blank=True, null=True)
    username = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.chat_id} ({self.username})"