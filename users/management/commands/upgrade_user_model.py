from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.db.migrations.loader import MigrationLoader
from django.db.migrations.recorder import MigrationRecorder


INITIAL = ("users", "0001_initial")
LEGACY_AUTH = (
    "auth", "0012_alter_user_first_name_max_length",
)


class Command(BaseCommand):
    help = "Применить миграции, сохранив учётные записи из старой базы."

    def handle(self, *args, **options):
        with transaction.atomic():
            self.adopt_legacy_schema()
        call_command("migrate", verbosity=options["verbosity"])

    def adopt_legacy_schema(self):
        recorder = MigrationRecorder(connection)
        applied = recorder.applied_migrations()
        if INITIAL in applied or LEGACY_AUTH not in applied:
            return

        user = MigrationLoader(None).project_state([INITIAL]).apps.get_model(
            "users", "User",
        )
        with connection.cursor() as cursor:
            tables = set(connection.introspection.table_names(cursor))
            if user._meta.db_table not in tables:
                return
            models = [user] + [
                field.remote_field.through for field in user._meta.many_to_many
            ]
            for model in models:
                table = model._meta.db_table
                expected = {field.column for field in model._meta.local_fields}
                if table not in tables:
                    raise CommandError(f"В старой базе отсутствует {table}.")
                fields = connection.introspection.get_table_description(
                    cursor, table,
                )
                columns = {field.name for field in fields}
                if columns != expected:
                    raise CommandError(f"Неожиданная схема таблицы {table}.")
        # Первая миграция описывает уже существующие таблицы.
        recorder.record_applied(*INITIAL)
