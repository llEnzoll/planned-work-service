from datetime import timedelta
from urllib.parse import unquote

import pytest
from django.db import IntegrityError, transaction
from django.urls import resolve

from catalogue.models import Approval, Work


def test_work_relations_and_slug(work, owner):
    approval = Approval.objects.create(work=work, approved=True)
    assert owner.planned_works.get() == work
    assert work.approval == approval
    path = unquote(work.get_absolute_url())
    assert resolve(path).kwargs["slug"] == work.slug
    original = work.slug
    work.name = "Мониторинг"
    work.save()
    assert work.slug == original


def test_queryset_selects_active_work_by_date(work, owner):
    Work.objects.create(
        name="Отменённая работа", owner=owner, date=work.date, duration=2,
        status=Work.Status.CANCELLED,
    )
    Work.objects.create(
        name="Работа на другую дату", owner=owner, duration=1,
        date=work.date + timedelta(days=1), status=Work.Status.IN_PROGRESS,
    )
    assert list(Work.objects.active().for_date(work.date)) == [work]


def test_database_rejects_zero_duration(work):
    with pytest.raises(IntegrityError), transaction.atomic():
        Work.objects.filter(pk=work.pk).update(duration=0)
