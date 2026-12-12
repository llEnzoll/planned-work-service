import pytest
from django.core.management import call_command
from django.utils.timezone import localdate

from catalogue.models import Approval, Work
from db.database import SOURCE
from db.import_json import import_json


@pytest.fixture
def legacy_database(settings, tmp_path):
    settings.LEGACY_DATABASE = tmp_path / "works.sqlite"
    import_json(SOURCE, settings.LEGACY_DATABASE)
    return settings.LEGACY_DATABASE


@pytest.fixture
def imported_work(owner, legacy_database):
    call_command("import_legacy", database=legacy_database)
    work = Work.objects.get(pk=1)
    work.owner = owner
    work.save(update_fields=["owner"])
    return work


@pytest.fixture
def work(owner):
    return Work.objects.create(
        owner=owner, name="Обновление сервера", date=localdate(), duration=3,
    )


@pytest.fixture
def approval(work):
    return Approval.objects.create(work=work, approved=True)
