from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction

from catalogue.models import Approval, Work


class Command(BaseCommand):
    help = "Показать создание, чтение, обновление и удаление через ORM."

    @transaction.atomic
    def handle(self, *args, **options):
        work = Work.objects.create(
            name="Учебная проверка ORM", date=date.today(), duration=1,
        )
        Approval.objects.create(work=work)
        work = Work.objects.get(pk=work.pk)
        self.stdout.write(f"Создана работа {work.pk}: {work.name}")
        self.stdout.write(f"По обратной связи: {work.approval}")
        approval = Approval.objects.select_related("work").get(work=work)
        self.stdout.write(f"Работа из согласования: {approval.work.name}")
        Work.objects.filter(pk=work.pk).update(duration=2)
        work.refresh_from_db()
        self.stdout.write(f"Обновлена продолжительность: {work.duration} ч.")
        deleted, _ = work.delete()
        self.stdout.write(f"Удалено записей, включая согласование: {deleted}")
        transaction.set_rollback(True)
