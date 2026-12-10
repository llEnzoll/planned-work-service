from datetime import date
from urllib.parse import urlencode

from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Func, Q, Sum
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import SORT_OPTIONS, WorkFilterForm, WorkForm
from .models import Approval, Work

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
    form = WorkFilterForm(request.GET or None)
    if form.is_bound:
        form.is_valid()
    filters = getattr(form, "cleaned_data", {})
    selected = filters.get("date")
    query = filters.get("q")
    status = filters.get("status")
    approved = filters.get("approved")
    sort = filters.get("sort") or "date"
    if query:
        term = query.casefold()
        works = works.alias(folded_name=Func("name", function="CASEFOLD"))
        if filters.get("name_only"):
            works = works.filter(folded_name__contains=term)
        else:
            works = works.alias(
                folded_comment=Func("approval__comment", function="CASEFOLD"),
            ).filter(
                Q(folded_name__contains=term)
                | Q(folded_comment__contains=term),
            )
    if selected:
        works = works.for_date(selected)
    if status:
        works = works.filter(status=status)
    if approved == "yes":
        works = works.filter(approval__approved=True)
    if approved == "no":
        works = works.exclude(approval__approved=True)
    works = works.order_by(*SORT_OPTIONS[sort][1])
    page = Paginator(works, 5).get_page(request.GET.get("page"))
    query_params = {key: value for key, value in filters.items() if value}
    return render(request, "catalogue/list.html", {
        "works": page, "page": page, "query_params": urlencode(query_params),
        "form": form,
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


def editable_work(pk: int | None) -> Work | None:
    if pk is None:
        return None
    return get_object_or_404(Work.objects.active(), pk=pk)


@require_http_methods(["GET", "POST"])
def work_form(request: HttpRequest, pk: int | None = None) -> HttpResponse:
    if request.method == "POST":
        # SQLite начинает запись до проверки занятости.
        with transaction.atomic():
            work = editable_work(pk)
            form = WorkForm(request.POST, instance=work)
            if form.is_valid():
                saved = form.save()
                Approval.objects.get_or_create(work=saved)
                return redirect(saved)
    else:
        work = editable_work(pk)
        form = WorkForm(instance=work)
    return render(request, "catalogue/work_form.html", {
        "form": form, "work": work,
    })


@require_http_methods(["GET", "POST"])
def cancel_work(request: HttpRequest, pk: int) -> HttpResponse:
    work = get_object_or_404(Work, pk=pk)
    if request.method == "POST":
        Work.objects.active().filter(pk=pk).update(
            status=Work.Status.CANCELLED,
        )
        return redirect(work)
    if not work.is_active:
        return redirect(work)
    return render(request, "catalogue/cancel.html", {"work": work})
