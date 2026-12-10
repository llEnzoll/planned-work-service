from django.conf import settings
from django.http import Http404, HttpRequest, HttpResponse
from django.utils.html import format_html, format_html_join

from homepage.views import page
from models import PlannedWork
from storage import load_works
from works import find_work_by_id, sort_works_by_date


def read_works() -> list[PlannedWork]:
    return load_works(settings.BASE_DIR / "data" / "works.json")


def get_work(pk: int) -> PlannedWork:
    work = find_work_by_id(read_works(), pk)
    if work is None:
        raise Http404("Работа не найдена")
    return work


def work_list(request: HttpRequest) -> HttpResponse:
    rows = format_html_join(
        "", '<li><a href="/works/{}/">{}</a> · {}</li>',
        ((w.id, w.name, w.date) for w in sort_works_by_date(read_works())),
    )
    content = format_html("<ul>{}</ul>", rows) if rows else "<p>Нет работ.</p>"
    return page("Плановые работы", content)


def work_detail(request: HttpRequest, pk: int) -> HttpResponse:
    work = get_work(pk)
    content = format_html(
        '<p>{}</p><p>{} · {} ч. · {}</p>'
        '<a href="/works/{}/approval/">Согласование</a>',
        work.name, work.date, work.duration, work.status, work.id,
    )
    return page("Плановая работа", content)


def approval_detail(request: HttpRequest, pk: int) -> HttpResponse:
    work = get_work(pk)
    content = format_html(
        '<p>{}</p><p>{}</p><a href="/works/{}/">К работе</a>',
        work.name, work.approval, work.id,
    )
    return page("Согласование работы", content)
