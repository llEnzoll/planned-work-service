from datetime import date

from django.core.paginator import Paginator
from django.db.models import Count, Func, Q, Sum
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from .models import Work

SORT_BY = {
    "date": ("date", "pk"),
    "late": ("-date", "pk"),
    "duration": ("-duration", "date", "pk"),
    "name": ("name", "pk"),
}
STATUSES = dict(Work.Status.choices)


def work_date(request: HttpRequest) -> tuple[date | None, str]:
    value = request.GET.get("date", "")
    if not value:
        return None, ""
    try:
        return date.fromisoformat(value), ""
    except ValueError:
        return None, "Введите дату в формате ГГГГ-ММ-ДД."


def work_list(request: HttpRequest) -> HttpResponse:
    works = Work.objects.select_related("approval")
    selected, error = work_date(request)
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    approved = request.GET.get("approved", "")
    sort = request.GET.get("sort", "date")
    if query:
        works = works.alias(
            folded_name=Func("name", function="CASEFOLD"),
            folded_comment=Func("approval__comment", function="CASEFOLD"),
        ).filter(
            Q(folded_name__contains=query.casefold())
            | Q(folded_comment__contains=query.casefold()),
        )
    if selected:
        works = works.for_date(selected)
    if status in STATUSES:
        works = works.filter(status=status)
    if approved == "yes":
        works = works.filter(approval__approved=True)
    if approved == "no":
        works = works.exclude(approval__approved=True)
    works = works.order_by(*SORT_BY.get(sort, SORT_BY["date"]))
    page = Paginator(works, 5).get_page(request.GET.get("page"))
    query_params = request.GET.copy()
    query_params.pop("page", None)
    return render(request, "catalogue/list.html", {
        "works": page, "page": page, "query_params": query_params.urlencode(),
        "q": query, "selected": selected, "date_error": error,
        "statuses": STATUSES, "status": status, "approved": approved,
        "sort": sort,
    })


def work_detail(request: HttpRequest, slug: str) -> HttpResponse:
    work = get_object_or_404(
        Work.objects.select_related("approval"), slug=slug,
    )
    return render(request, "catalogue/detail.html", {"work": work})


def work_detail_by_id(request: HttpRequest, pk: int) -> HttpResponse:
    return redirect(get_object_or_404(Work, pk=pk))


def approval_detail(request: HttpRequest, pk: int) -> HttpResponse:
    work = get_object_or_404(Work.objects.select_related("approval"), pk=pk)
    return render(request, "catalogue/approval.html", {"work": work})


def availability(request: HttpRequest) -> HttpResponse:
    selected, error = work_date(request)
    works = Work.objects.none()
    if selected:
        works = Work.objects.active().for_date(selected)
    return render(request, "catalogue/availability.html", {
        "selected": selected, "date_error": error, "works": works,
    })


def statistics(request: HttpRequest) -> HttpResponse:
    works = Work.objects.all()
    rows = works.values("status").annotate(
        total=Count("pk"), hours=Sum("duration"),
    ).order_by("status")
    totals = works.aggregate(
        total=Count("pk"), hours=Sum("duration", default=0),
    )
    busy_days = works.active().values("date").annotate(
        hours=Sum("duration"),
    ).filter(hours__gt=4).order_by("date")
    for row in rows:
        row["status"] = STATUSES.get(row["status"], row["status"])
    return render(request, "catalogue/statistics.html", {
        "rows": rows, "totals": totals, "busy_days": busy_days,
    })
