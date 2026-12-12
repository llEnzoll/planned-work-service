from datetime import timedelta
from urllib.parse import unquote

import pytest
from django.db import IntegrityError, transaction
from django.urls import resolve

from catalogue.models import Work


def test_work_relations_and_slug(work, owner, approval):
    stored = owner.planned_works.get()
    assert stored.pk == work.pk
    assert str(stored) == "Обновление сервера"
    assert (stored.date, stored.duration) == (work.date, 3)
    assert stored.approval == approval
    assert stored.approval.approved
    path = unquote(work.get_absolute_url())
    assert resolve(path).kwargs["slug"] == work.slug
    original = work.slug
    work.name = "Мониторинг"
    work.save()
    assert work.slug == original


def test_queryset_selects_active_work_by_date(work, owner):
    in_progress = Work.objects.create(
        name="Выполняемая работа", owner=owner, date=work.date, duration=2,
        status=Work.Status.IN_PROGRESS,
    )
    Work.objects.create(
        name="Отменённая работа", owner=owner, date=work.date, duration=2,
        status=Work.Status.CANCELLED,
    )
    Work.objects.create(
        name="Завершённая работа", owner=owner, date=work.date, duration=2,
        status=Work.Status.COMPLETED,
    )
    Work.objects.create(
        name="Работа на другую дату", owner=owner, duration=1,
        date=work.date + timedelta(days=1), status=Work.Status.IN_PROGRESS,
    )
    active_works = Work.objects.active().for_date(work.date)
    assert list(active_works) == [work, in_progress]


def test_database_rejects_zero_duration(work):
    with pytest.raises(IntegrityError), transaction.atomic():
        Work.objects.filter(pk=work.pk).update(duration=0)
