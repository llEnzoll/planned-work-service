import pytest
from django.urls import reverse

from db.database import SOURCE, connect
from db.import_json import import_json


@pytest.fixture
def legacy_database(settings, tmp_path):
    settings.LEGACY_DATABASE = tmp_path / "works.sqlite"
    import_json(SOURCE, settings.LEGACY_DATABASE)
    return settings.LEGACY_DATABASE


def test_work_pages(client, legacy_database):
    assert client.get(reverse("home")).status_code == 200
    assert client.get(reverse("works:list")).status_code == 200
    assert client.get(reverse("works:detail", args=[1])).status_code == 200
    url = reverse("works:approval", args=[1])
    assert client.get(url).status_code == 200
    url = reverse("works:detail", args=[9999])
    assert client.get(url).status_code == 404


def test_template_layout_and_custom_404(client, settings):
    settings.DEBUG = False
    response = client.get(reverse("home"))
    assert response.context is not None
    assert b"service.css" in response.content
    assert b"calendar.png" in response.content
    response = client.get("/missing/")
    assert response.status_code == 404
    assert "404.html" in [template.name for template in response.templates]


def test_sql_import_is_repeatable(legacy_database):
    import_json(SOURCE, legacy_database)
    with connect(legacy_database) as connection:
        assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        sql = "SELECT w.date, a.approved FROM works w JOIN approvals a " \
              "ON a.work_id=w.id"
        assert [tuple(row) for row in connection.execute(sql)] == [
            ("2026-09-20", 1),
        ]


def test_sql_summaries(client, legacy_database):
    url = reverse("works:availability")
    assert len(client.get(url, {"date": "2026-09-20"}).context["works"]) == 1
    assert not client.get(url, {"date": "2026-09-21"}).context["works"]
    assert client.get(url, {"date": "bad"}).context["date_error"]
    response = client.get(reverse("works:statistics"))
    assert response.context["rows"][0]["hours"] == 3
