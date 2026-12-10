from django.db import models
from django.urls import reverse


class Work(models.Model):
    name = models.CharField("название", max_length=200)
    date = models.DateField("дата выполнения", db_index=True)
    duration = models.PositiveIntegerField("продолжительность, ч")
    status = models.CharField(
        "статус", max_length=32, default="Запланирована",
    )

    class Meta:
        ordering = ["date", "pk"]
        verbose_name = "плановая работа"
        verbose_name_plural = "плановые работы"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(duration__gt=0),
                name="work_positive_duration",
            ),
        ]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("works:detail", args=[self.pk])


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
