import sqlite3
from datetime import date

from django.conf import settings
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import render

from db.database import connect

WORKS_SQL = """
    SELECT w.id, w.name, w.date, w.duration, s.name AS status,
           a.approved, a.comment
    FROM works w
    JOIN statuses s ON s.id = w.status_id
    LEFT JOIN approvals a ON a.work_id = w.id
"""


def work_date(request: HttpRequest) -> tuple[date | None, str]:
    value = request.GET.get("date", "")
    if not value:
        return None, ""
    try:
        return date.fromisoformat(value), ""
    except ValueError:
        return None, "Введите дату в формате ГГГГ-ММ-ДД."


def get_work(pk: int) -> sqlite3.Row:
    with connect(settings.LEGACY_DATABASE) as connection:
        work = connection.execute(
            WORKS_SQL + " WHERE w.id = ?", (pk,),
        ).fetchone()
    if work is None:
        raise Http404("Работа не найдена")
    return work


def work_list(request: HttpRequest) -> HttpResponse:
    with connect(settings.LEGACY_DATABASE) as connection:
        works = connection.execute(
            WORKS_SQL + " ORDER BY w.date, w.id",
        ).fetchall()
    return render(request, "catalogue/list.html", {"works": works})


def work_detail(request: HttpRequest, pk: int) -> HttpResponse:
    return render(request, "catalogue/detail.html", {"work": get_work(pk)})


def approval_detail(request: HttpRequest, pk: int) -> HttpResponse:
    return render(request, "catalogue/approval.html", {"work": get_work(pk)})


def availability(request: HttpRequest) -> HttpResponse:
    selected, error = work_date(request)
    works = []
    if selected:
        with connect(settings.LEGACY_DATABASE) as connection:
            works = connection.execute(
                WORKS_SQL + " WHERE w.date = ? AND s.name != ? ORDER BY w.id",
                (selected.isoformat(), "Завершена"),
            ).fetchall()
    return render(request, "catalogue/availability.html", {
        "selected": selected, "date_error": error, "works": works,
    })


def statistics(request: HttpRequest) -> HttpResponse:
    with connect(settings.LEGACY_DATABASE) as connection:
        rows = connection.execute(
            "SELECT s.name AS status, COUNT(w.id) AS total,"
            " COALESCE(SUM(w.duration), 0) AS hours"
            " FROM statuses s LEFT JOIN works w ON s.id = w.status_id"
            " GROUP BY s.id ORDER BY s.name",
        ).fetchall()
    return render(request, "catalogue/statistics.html", {"rows": rows})
