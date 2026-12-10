from datetime import date
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from catalogue.models import Approval, Work
from db.database import connect


STATUS_CODES = {status.label: status for status in Work.Status}


class Command(BaseCommand):
    help = "Перенос работ и согласований из базы SQLite ПР7."

    def add_arguments(self, parser):
        parser.add_argument("--database", type=Path,
                            default=settings.LEGACY_DATABASE)

    @transaction.atomic
    def handle(self, *args, **options):
        legacy_db = options["database"]
        if not legacy_db.is_file():
            raise CommandError("Сначала выполните python -m db.import_json.")

        created_count = 0
        with connect(legacy_db) as connection:
            rows = connection.execute(
                "SELECT w.*, s.name AS status, a.comment, a.approved"
                " FROM works w JOIN statuses s ON s.id = w.status_id"
                " LEFT JOIN approvals a ON a.work_id = w.id"
                " ORDER BY w.id",
            )
            for row in rows:
                work, created = Work.objects.get_or_create(
                    pk=row["id"],
                    defaults={
                        "name": row["name"],
                        "date": date.fromisoformat(row["date"]),
                        "duration": row["duration"],
                        "status": STATUS_CODES.get(
                            row["status"], row["status"],
                        ),
                    },
                )
                if created:
                    Approval.objects.create(
                        work=work,
                        approved=bool(row["approved"]),
                        comment=row["comment"] or "",
                    )
                    created_count += 1
        self.stdout.write(f"Перенесено работ: {created_count}")
