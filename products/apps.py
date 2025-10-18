from django.apps import AppConfig

class ProductsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'products'

    def ready(self):
        # import signals to ensure they are registered
        try:
            from . import signals  # noqa
        except Exception:
            pass
