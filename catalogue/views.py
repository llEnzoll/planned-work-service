from datetime import date
from urllib.parse import urlencode

from django.db import transaction
from django.db.models import Count, Func, Q, Sum
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from config.mixins import DataMixin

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


class WorkListView(DataMixin, ListView):
    model = Work
    template_name = "catalogue/list.html"
    context_object_name = "works"
    page_title = "Плановые работы"

    def get_queryset(self):
        works = Work.objects.select_related("approval")
        self.filter_form = WorkFilterForm(self.request.GET or None)
        if self.filter_form.is_bound:
            self.filter_form.is_valid()
        self.filters = getattr(self.filter_form, "cleaned_data", {})
        filters = self.filters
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
                    folded_comment=Func(
                        "approval__comment", function="CASEFOLD",
                    ),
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
        return works

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = self.filter_form
        context["query_params"] = urlencode({
            key: value for key, value in self.filters.items() if value
        })
        return context


class WorkDetailView(DataMixin, DetailView):
    queryset = Work.objects.select_related("approval")
    template_name = "catalogue/detail.html"
    context_object_name = "work"

    def get_page_title(self):
        return self.object.name


class ApprovalDetailView(WorkDetailView):
    template_name = "catalogue/approval.html"
    page_title = "Согласование"

    def get_page_title(self):
        return self.page_title


def work_detail_by_id(request: HttpRequest, pk: int) -> HttpResponse:
    return redirect(get_object_or_404(Work, pk=pk))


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


class WorkFormMixin(DataMixin):
    form_class = WorkForm
    template_name = "catalogue/work_form.html"
    context_object_name = "work"
    http_method_names = ["get", "head", "post", "options"]

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)
        Approval.objects.get_or_create(work=self.object)
        return response


class WorkCreateView(WorkFormMixin, CreateView):
    page_title = "Создать работу"

    def form_valid(self, form):
        if self.request.user.is_authenticated:
            form.instance.owner = self.request.user
        return super().form_valid(form)


class WorkUpdateView(WorkFormMixin, UpdateView):
    page_title = "Редактировать работу"

    def get_queryset(self):
        return Work.objects.active()


class WorkCancelView(DataMixin, DetailView):
    model = Work
    template_name = "catalogue/cancel.html"
    context_object_name = "work"
    page_title = "Отменить работу"

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        if not self.object.is_active:
            return redirect(self.object)
        return self.render_to_response(self.get_context_data())

    def post(self, request, *args, **kwargs):
        work = self.get_object()
        self.get_queryset().active().filter(pk=work.pk).update(
            status=Work.Status.CANCELLED,
        )
        return redirect(work)
