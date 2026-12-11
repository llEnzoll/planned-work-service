from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    # Совместимость с таблицей стандартной модели в существующих базах.
    id = models.AutoField(primary_key=True)

    display_name = models.CharField("имя для отображения", max_length=150)
    REQUIRED_FIELDS = ["email", "display_name"]

    def __str__(self):
        return self.display_name or self.username

    class Meta:
        db_table = "auth_user"
        verbose_name = "пользователь"
        verbose_name_plural = "пользователи"
