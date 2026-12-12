from uuid import uuid4

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from django.utils.timezone import localdate


class WorkQuerySet(models.QuerySet):
    def active(self):
        return self.filter(
            status__in=Work.active_statuses(),
        )

    def for_date(self, date):
        return self.filter(date=date)


class Work(models.Model):
    class Status(models.TextChoices):
        PLANNED = "planned", "Запланирована"
        IN_PROGRESS = "in_progress", "Выполняется"
        COMPLETED = "completed", "Завершена"
        CANCELLED = "cancelled", "Отменена"

    objects = WorkQuerySet.as_manager()

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        related_name="planned_works", verbose_name="владелец",
        null=True, blank=True,
    )
    name = models.CharField("название", max_length=200)
    date = models.DateField("дата выполнения", db_index=True)
    duration = models.PositiveIntegerField("продолжительность, ч")
    status = models.CharField(
        "статус", max_length=32, choices=Status.choices,
        default=Status.PLANNED,
    )

    slug = models.SlugField(
        "адрес", max_length=100, unique=True, allow_unicode=True,
        editable=False,
    )

    class Meta:
        ordering = ["date", "pk"]
        permissions = [
            ("view_workload", "Может просматривать подробную загрузку"),
        ]
        verbose_name = "плановая работа"
        verbose_name_plural = "плановые работы"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(duration__gt=0),
                name="work_positive_duration",
            ),
        ]

    @classmethod
    def active_statuses(cls):
        return cls.Status.PLANNED, cls.Status.IN_PROGRESS

    @property
    def is_active(self):
        return self.status in self.active_statuses()

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self.date is None or self.date >= localdate():
            return

        keeps_existing_date = (
            not self._state.adding
            and type(self).objects.using(self._state.db).filter(
                pk=self.pk, date=self.date,
            ).exists()
        )
        if not keeps_existing_date:
            raise ValidationError({"date": "Дата выполнения уже прошла."})

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name, allow_unicode=True)[:65] or "work"
            self.slug = f"{base}-{uuid4().hex}"
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("works:detail", args=[self.slug])


class Approval(models.Model):
    work = models.OneToOneField(
        Work, on_delete=models.CASCADE, related_name="approval",
        verbose_name="работа",
    )
    approved = models.BooleanField("согласовано", default=False)
    comment = models.TextField("комментарий", blank=True)

    class Meta:
        verbose_name = "согласование"
        verbose_name_plural = "согласования"

    def __str__(self):
        return "Согласовано" if self.approved else "Не согласовано"
