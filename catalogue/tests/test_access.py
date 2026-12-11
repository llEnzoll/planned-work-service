from urllib.parse import parse_qs, urlsplit

import pytest
from django.urls import reverse

from catalogue.models import Work


@pytest.mark.parametrize("route", ["works:list", "works:create"])
def test_guest_is_redirected_to_login(client, route):
    url = reverse(route)
    response = client.get(url)
    assert response.status_code == 302
    parts = urlsplit(response.url)
    assert parts.path == reverse("users:login")
    assert parse_qs(parts.query)["next"] == [url]


def test_accounts_only_list_their_own_records(
    authenticated_client, work, other_owner,
):
    other_work = Work.objects.create(
        owner=other_owner, name="Подготовка маршрутизатора",
        date=work.date, duration=1,
    )
    url = reverse("works:list")
    assert list(authenticated_client.get(url).context["works"]) == [work]
    authenticated_client.force_login(other_owner)
    assert list(authenticated_client.get(url).context["works"]) == [other_work]


@pytest.mark.parametrize(("route", "method"), [
    ("works:detail", "get"),
    ("works:by_id", "get"),
    ("works:approval", "get"),
    ("works:edit", "get"),
    ("works:edit", "post"),
    ("works:cancel", "get"),
    ("works:cancel", "post"),
])
def test_other_account_cannot_read_or_change_a_record(
    client, work, other_owner, route, method,
):
    client.force_login(other_owner)
    key = work.slug if route == "works:detail" else work.pk
    url = reverse(route, args=[key])
    data = {"name": "Чужая правка", "date": work.date, "duration": 8}
    assert getattr(client, method)(url, data).status_code == 404
    work.refresh_from_db()
    assert work.name == "Обновление сервера"
    assert work.duration == 3
    assert work.status == Work.Status.PLANNED


def test_posted_owner_cannot_override_signed_in_account(
    authenticated_client, work, owner, other_owner,
):
    response = authenticated_client.post(reverse("works:create"), {
        "name": "Новая работа", "date": work.date, "duration": 1,
        "owner": other_owner.pk,
    })
    assert response.status_code == 302
    assert Work.objects.get(name="Новая работа").owner == owner


def test_public_availability_does_not_expose_work_names(client, work):
    response = client.get(reverse("works:availability"), {"date": work.date})
    assert response.context["work_count"] == 1
    assert work.name.encode("utf-8") not in response.content
    assert client.get(reverse("works:statistics")).status_code == 200
