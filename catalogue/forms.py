from django import forms
from django.db.models import Func
from django.utils.timezone import localdate

from .models import Approval, Work


SORT_OPTIONS = {
    "date": ("По дате", ("date", "pk")),
    "late": ("По дате, сначала поздние", ("-date", "pk")),
    "duration": ("По продолжительности", ("-duration", "date", "pk")),
    "name": ("По названию", ("name", "pk")),
    "new": ("Сначала недавно добавленные", ("-pk",)),
}


class WorkFilterForm(forms.Form):
    q = forms.CharField(label="Поиск", max_length=200, required=False)
    name_only = forms.BooleanField(label="Только в названии", required=False)
    date = forms.DateField(
        label="Дата", required=False,
        widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
    )
    status = forms.ChoiceField(
        label="Статус", required=False,
    )
    approved = forms.ChoiceField(
        label="Согласование", required=False,
        choices=[
            ("", "Все"), ("yes", "Согласовано"), ("no", "Не согласовано"),
        ],
    )
    sort = forms.ChoiceField(
        label="Порядок", required=False, initial="date",
        choices=[(key, item[0]) for key, item in SORT_OPTIONS.items()],
    )

    def __init__(self, *args, statuses=Work.Status.choices, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["status"].choices = [("", "Все"), *statuses]


class WorkForm(forms.ModelForm):
    duration = forms.IntegerField(label="Продолжительность, ч", min_value=1)

    class Meta:
        model = Work
        fields = ["name", "date", "duration"]
        widgets = {
            "date": forms.DateInput(
                format="%Y-%m-%d", attrs={"type": "date"},
            ),
        }
        help_texts = {"name": "Укажите название работы или её объект."}

    def __init__(self, *args, owner, **kwargs):
        super().__init__(*args, **kwargs)
        self.owner = owner
        today = localdate()
        if not self.instance.date or self.instance.date >= today:
            self.fields["date"].widget.attrs["min"] = today.isoformat()

    def clean(self):
        data = super().clean()
        name = data.get("name")
        day = data.get("date")
        if name and day:
            clashes = active_work_conflicts(self.owner, day, name)
            if self.instance.pk:
                clashes = clashes.exclude(pk=self.instance.pk)
            if clashes.exists():
                raise forms.ValidationError(
                    "На эту дату уже запланирована активная работа "
                    "с таким названием.",
                )
        return data


def active_work_conflicts(owner, day, name):
    return Work.objects.active().for_date(day).filter(owner=owner).alias(
        folded_name=Func("name", function="CASEFOLD"),
    ).filter(folded_name=name.casefold())


class WorkStatusForm(forms.ModelForm):
    class Meta:
        model = Work
        fields = ["status"]

    def clean_status(self):
        status = self.cleaned_data["status"]
        if status in Work.active_statuses() and not self.instance.is_active:
            work = self.instance
            conflicts = active_work_conflicts(work.owner, work.date, work.name)
            if conflicts.exists():
                raise forms.ValidationError(
                    "На эту дату уже есть активная работа с таким названием.",
                )
        return status


class WorkApprovalForm(forms.ModelForm):
    class Meta:
        model = Approval
        fields = ["approved", "comment"]
        widgets = {"comment": forms.Textarea(attrs={"rows": 3})}
