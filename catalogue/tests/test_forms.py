from datetime import timedelta

import pytest
from django.test import Client
from django.urls import reverse
from django.utils.timezone import localdate

from catalogue.models import Work


@pytest.mark.django_db
def test_work_form_create_edit_cancel_and_reuse_date(authenticated_client):
    client = authenticated_client
    create = reverse("works:create")
    today = localdate()
    data = {"name": "Проверка сервера", "date": today, "duration": 3}
    form = client.get(create).context["form"]
    assert form.fields["date"].widget.attrs["min"] == today.isoformat()
    invalid = client.post(create, {**data, "date": today - timedelta(days=1)})
    assert "date" in invalid.context["form"].errors
    response = client.post(create, data)
    assert response.status_code == 302
    work = Work.objects.get()
    assert response.url == work.get_absolute_url()
    assert not work.approval.approved

    duplicate = client.post(create, {**data, "name": "проверка сервера"})
    assert duplicate.context["form"].non_field_errors()
    assert Work.objects.count() == 1

    edit_url = reverse("works:edit", args=[work.pk])
    assert client.post(edit_url, {**data, "duration": 2}).status_code == 302
    work.refresh_from_db()
    assert work.duration == 2

    cancel_url = reverse("works:cancel", args=[work.pk])
    assert client.get(cancel_url).status_code == 200
    work.refresh_from_db()
    assert work.status == Work.Status.PLANNED
    assert client.post(cancel_url).status_code == 302
    work.refresh_from_db()
    assert work.status == Work.Status.CANCELLED
    assert client.post(create, data).status_code == 302


@pytest.mark.django_db
def test_forms_reject_invalid_values_and_enforce_csrf(authenticated_client):
    client = authenticated_client
    response = client.get(reverse("works:list"), {
        "date": "invalid", "status": "invalid", "sort": "invalid",
    })
    assert response.status_code == 200
    assert set(response.context["form"].errors) == {"date", "status", "sort"}
    create = reverse("works:create")
    assert Client(enforce_csrf_checks=True).post(create).status_code == 403
    assert client.get(reverse("works:edit", args=[999])).status_code == 404
    assert client.post(reverse("works:cancel", args=[999])).status_code == 404


def test_work_form_rejects_non_positive_duration(owner, work):
    from catalogue.forms import WorkForm

    form = WorkForm(
        {"name": "Мониторинг", "date": work.date, "duration": 0},
        owner=owner,
    )
    assert not form.is_valid()
    assert "duration" in form.errors


def test_edit_form_rejects_conflict_with_another_work(owner, work):
    from catalogue.forms import WorkForm

    another = Work.objects.create(
        owner=owner, name="Замена диска", date=work.date, duration=2,
    )
    form = WorkForm(
        {"name": work.name, "date": work.date, "duration": 2},
        instance=another, owner=owner,
    )
    assert not form.is_valid()
    assert form.non_field_errors()
