from django.apps import AppConfig


class CafeConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'app.cafe'

    def ready(self):
        import app.cafe.signals