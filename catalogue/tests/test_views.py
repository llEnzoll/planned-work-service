import re
from datetime import timedelta
from html import unescape
from urllib.parse import parse_qs, urlsplit

import pytest

from django.core.management import call_command
from django.urls import reverse

from catalogue.models import Work
from catalogue.views import WorkListView
from db.database import SOURCE, connect
from db.import_json import import_json


def test_work_pages(authenticated_client, imported_work):
    client = authenticated_client
    assert client.get(reverse("home")).status_code == 200
    assert client.get(reverse("works:list")).status_code == 200
    assert client.get(imported_work.get_absolute_url()).status_code == 200
    url = reverse("works:approval", args=[1])
    assert client.get(url).status_code == 200
    url = reverse("works:by_id", args=[9999])
    assert client.get(url).status_code == 404


def test_sql_import_is_repeatable(legacy_database):
    import_json(SOURCE, legacy_database)
    with connect(legacy_database) as connection:
        assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        sql = "SELECT w.date, a.approved FROM works w JOIN approvals a " \
              "ON a.work_id=w.id"
        assert [tuple(row) for row in connection.execute(sql)] == [
            ("2026-09-20", 1),
        ]


def test_orm_summaries(client, imported_work):
    url = reverse("works:availability")
    assert client.get(url, {"date": "2026-09-20"}).context["work_count"] == 1
    assert not client.get(url, {"date": "2026-09-21"}).context["work_count"]
    assert client.get(url, {"date": "bad"}).context["date_error"]
    response = client.get(reverse("works:statistics"))
    assert response.context["rows"][0]["hours"] == 3


def test_orm_import_preserves_approval(imported_work, legacy_database):
    call_command("import_legacy", database=legacy_database)
    assert Work.objects.count() == 1
    assert imported_work.approval.approved


@pytest.mark.parametrize("page_size", [5, 2])
def test_filter_and_pagination_preserve_search(
    authenticated_client, imported_work, monkeypatch, page_size,
):
    monkeypatch.setattr(WorkListView, "paginate_by", page_size)
    client = authenticated_client
    for number in range(6):
        Work.objects.create(
            name=f"Плановая работа {number}",
            date=imported_work.date, owner=imported_work.owner,
            duration=number + 1,
        )
    filters = {
        "q": "планов", "status": Work.Status.PLANNED, "sort": "duration",
        "date": imported_work.date.isoformat(),
    }
    response = client.get(reverse("works:list"), filters)
    assert len(response.context["works"]) == page_size
    assert response.context["works"][0].duration == 6
    assert response.context["page_obj"].paginator.count == 7
    next_link = re.search(
        r'href="([^"]+)">Далее</a>', response.content.decode(),
    )
    assert next_link
    href = unescape(next_link[1])
    assert parse_qs(urlsplit(href).query) == {
        key: [value] for key, value in {**filters, "page": "2"}.items()
    }
    next_page = client.get(reverse("works:list") + href)
    assert next_page.context["page_obj"].number == 2
    assert len(next_page.context["works"]) == 2
    assert all(
        work.date == imported_work.date for work in next_page.context["works"]
    )


def test_slug_and_legacy_link(authenticated_client, imported_work):
    client = authenticated_client
    url = imported_work.get_absolute_url()
    assert imported_work.slug
    response = client.get(reverse("works:by_id", args=[imported_work.pk]))
    assert response.status_code == 302
    assert response.url == url
    assert client.get(url).status_code == 200


def test_cancelled_work_is_excluded_from_availability(client, imported_work):
    imported_work.status = Work.Status.CANCELLED
    imported_work.save(update_fields=["status"])
    response = client.get(reverse("works:availability"), {
        "date": imported_work.date.isoformat(),
    })
    assert response.context["work_count"] == 0


def test_admin_work_list(admin_client):
    response = admin_client.get(reverse("admin:catalogue_work_changelist"))
    assert response.status_code == 200


def test_search_can_exclude_approval_comments(
    authenticated_client, imported_work,
):
    client = authenticated_client
    approval = imported_work.approval
    approval.comment = "Согласовано руководителем"
    approval.save(update_fields=["comment"])
    params = {"q": "согласовано"}
    url = reverse("works:list")
    assert len(client.get(url, params).context["page_obj"]) == 1
    assert not list(client.get(url, {
        **params, "name_only": "on",
    }).context["page_obj"])


def test_primary_pages_use_generic_views():
    from django.urls import resolve
    from django.views import generic

    cases = (
        ("/", generic.TemplateView),
        ("/works/", generic.ListView),
        ("/works/card/sample/", generic.DetailView),
        ("/works/new/", generic.CreateView),
        ("/works/1/edit/", generic.UpdateView),
    )
    for path, base in cases:
        assert issubclass(resolve(path).func.view_class, base)


def test_dates_status_approval_and_single_field_sort(
    authenticated_client, work, owner, approval,
):
    latest = Work.objects.create(
        owner=owner, name="Мониторинг", date=work.date, duration=1,
    )
    Work.objects.create(
        owner=owner, name="Другой день", date=work.date + timedelta(days=1),
        duration=2,
    )
    Work.objects.create(
        owner=owner, name="Выполняется", date=work.date, duration=2,
        status=Work.Status.IN_PROGRESS,
    )
    filters = {"date": work.date, "status": Work.Status.PLANNED, "sort": "new"}
    url = reverse("works:list")
    response = authenticated_client.get(url, filters)
    assert list(response.context["works"]) == [latest, work]
    response = authenticated_client.get(url, {**filters, "approved": "yes"})
    assert list(response.context["works"]) == [work]
    response = authenticated_client.get(url, {**filters, "approved": "no"})
    assert list(response.context["works"]) == [latest]
