from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction


class Command(BaseCommand):
    help = "Добавить пользователя в группу просмотра подробной загрузки."

    def add_arguments(self, parser):
        parser.add_argument("username")

    @transaction.atomic
    def handle(self, *args, **options):
        user_model = get_user_model()
        try:
            user = user_model.objects.get(username=options["username"])
        except user_model.DoesNotExist as error:
            raise CommandError("Пользователь не найден.") from error
        permission = Permission.objects.get(
            content_type__app_label="catalogue",
            content_type__model="work",
            codename="view_workload",
        )
        group, _ = Group.objects.get_or_create(name="Аналитики")
        group.permissions.add(permission)
        user.groups.add(group)
        self.stdout.write(f"{user.username}: доступ к загрузке выдан.")
