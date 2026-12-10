from django.apps import AppConfig
from django.db.backends.signals import connection_created


def register_casefold(sender, connection, **kwargs):
    if connection.vendor == "sqlite":
        connection.connection.create_function(
            "CASEFOLD", 1,
            lambda value: value.casefold() if value is not None else None,
            deterministic=True,
        )


class CatalogueConfig(AppConfig):
    name = "catalogue"

    def ready(self):
        connection_created.connect(register_casefold)
