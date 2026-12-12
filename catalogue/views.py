from datetime import date
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Count, Func, Q, Sum
from django.http import HttpRequest, HttpResponse, QueryDict
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from config.mixins import DataMixin

from .forms import (
    SORT_OPTIONS, WorkApprovalForm, WorkFilterForm, WorkForm, WorkStatusForm,
)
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


class OwnedWorkMixin(LoginRequiredMixin):
    model = Work

    def get_queryset(self):
        return super().get_queryset().filter(owner=self.request.user)


class WorkListView(OwnedWorkMixin, DataMixin, ListView):
    template_name = "catalogue/list.html"
    context_object_name = "works"
    paginate_by = 5
    page_title = "Активные работы"
    is_history = False

    def get_queryset(self):
        works = super().get_queryset().select_related("approval")
        statuses = [
            (code, label) for code, label in Work.Status.choices
            if (code in Work.active_statuses()) != self.is_history
        ]
        self.filter_form = WorkFilterForm(
            self.request.GET or None, statuses=statuses,
        )
        if self.is_history:
            works = works.exclude(status__in=Work.active_statuses())
        else:
            works = works.active()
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
        context["is_history"] = self.is_history
        context["list_url_name"] = (
            "works:history" if self.is_history else "works:list"
        )
        context["query_params"] = QueryDict(urlencode({
            key: value for key, value in self.filters.items() if value
        }))
        return context


class WorkDetailView(OwnedWorkMixin, DataMixin, DetailView):
    queryset = Work.objects.select_related("approval")
    template_name = "catalogue/detail.html"
    context_object_name = "work"

    def get_page_title(self):
        return self.object.name

    def get_management_forms(self, action=None):
        user = self.request.user
        if not user.is_staff:
            return {}

        data = self.request.POST if action else None
        forms = {}
        if user.has_perm("catalogue.change_work"):
            forms["status"] = WorkStatusForm(
                data if action == "status" else None,
                instance=self.object, prefix="status",
            )

        approval = getattr(self.object, "approval", None)
        permission = "change_approval" if approval else "add_approval"
        if user.has_perm(f"catalogue.{permission}"):
            forms["approval"] = WorkApprovalForm(
                data if action == "approval" else None,
                instance=approval or Approval(work=self.object),
                prefix="approval",
            )
        return forms

    def get_context_data(self, **kwargs):
        if "management_forms" not in kwargs:
            kwargs["management_forms"] = self.get_management_forms()
        return super().get_context_data(**kwargs)

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        action = request.POST.get("action")
        forms = self.get_management_forms(action)
        if action not in forms:
            raise PermissionDenied
        form = forms[action]
        if form.is_valid():
            form.save()
            messages.success(request, "Изменения сохранены.")
            return redirect(self.object)
        return self.render_to_response(
            self.get_context_data(management_forms=forms),
        )


class ApprovalDetailView(WorkDetailView):
    http_method_names = ["get", "head", "options"]
    template_name = "catalogue/approval.html"
    page_title = "Согласование"

    def get_page_title(self):
        return self.page_title


@login_required
def work_detail_by_id(request: HttpRequest, pk: int) -> HttpResponse:
    return redirect(get_object_or_404(Work, pk=pk, owner=request.user))


def availability(request: HttpRequest) -> HttpResponse:
    selected, error = work_date(request)
    work_count = 0
    if selected:
        work_count = Work.objects.active().for_date(selected).count()
    return render(request, "catalogue/availability.html", {
        "selected": selected, "date_error": error, "work_count": work_count,
    })


def statistics(request: HttpRequest) -> HttpResponse:
    works = Work.objects.all()
    rows = works.values("status").annotate(
        total=Count("pk"), hours=Sum("duration"),
    ).order_by("status")
    totals = works.aggregate(
        total=Count("pk"), hours=Sum("duration", default=0),
    )
    show_workload = request.user.has_perm("catalogue.view_workload")
    busy_days = ()
    if show_workload:
        busy_days = works.active().values("date").annotate(
            hours=Sum("duration"),
        ).filter(hours__gt=4).order_by("date")
    for row in rows:
        row["status"] = STATUSES.get(row["status"], row["status"])
    return render(request, "catalogue/statistics.html", {
        "rows": rows, "totals": totals, "busy_days": busy_days,
        "show_workload": show_workload,
    })


class WorkFormMixin(DataMixin):
    form_class = WorkForm
    template_name = "catalogue/work_form.html"
    context_object_name = "work"
    http_method_names = ["get", "head", "post", "options"]

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

    def get_form_kwargs(self):
        return {**super().get_form_kwargs(), "owner": self.request.user}

    def form_valid(self, form):
        response = super().form_valid(form)
        Approval.objects.get_or_create(work=self.object)
        return response


class WorkCreateView(LoginRequiredMixin, WorkFormMixin, CreateView):
    page_title = "Создать работу"

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class WorkUpdateView(OwnedWorkMixin, WorkFormMixin, UpdateView):
    page_title = "Редактировать работу"

    def get_queryset(self):
        return super().get_queryset().active()


class WorkCancelView(OwnedWorkMixin, DataMixin, DetailView):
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
