from django.conf import settings
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import render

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
    return render(request, "catalogue/list.html", {
        "works": sort_works_by_date(read_works()),
    })


def work_detail(request: HttpRequest, pk: int) -> HttpResponse:
    return render(request, "catalogue/detail.html", {"work": get_work(pk)})


def approval_detail(request: HttpRequest, pk: int) -> HttpResponse:
    return render(request, "catalogue/approval.html", {"work": get_work(pk)})
