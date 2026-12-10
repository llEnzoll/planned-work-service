from django.db import migrations, models
from django.utils.text import slugify


STATUS_CODES = {
    "Запланирована": "planned",
    "Выполняется": "in_progress",
    "Завершена": "completed",
    "Отменена": "cancelled",
}


def convert_statuses_and_set_slugs(apps, schema_editor):
    work_model = apps.get_model("catalogue", "Work")
    works = work_model.objects.using(schema_editor.connection.alias)
    for label, code in STATUS_CODES.items():
        works.filter(status=label).update(status=code)
    for work in works.iterator():
        base = slugify(work.name, allow_unicode=True)[:65] or "work"
        works.filter(pk=work.pk).update(slug=f"{base}-{work.pk}")


def restore_status_labels(apps, schema_editor):
    work_model = apps.get_model("catalogue", "Work")
    works = work_model.objects.using(schema_editor.connection.alias)
    for label, code in STATUS_CODES.items():
        works.filter(status=code).update(status=label)


class Migration(migrations.Migration):
    dependencies = [("catalogue", "0001_initial")]
    operations = [
        migrations.AddField(
            model_name="work", name="slug",
            field=models.SlugField(
                "адрес", max_length=100, allow_unicode=True,
                editable=False, null=True,
            ),
        ),
        migrations.RunPython(
            convert_statuses_and_set_slugs, restore_status_labels,
        ),
        migrations.AlterField(
            model_name="work", name="slug",
            field=models.SlugField(
                "адрес", max_length=100, allow_unicode=True,
                editable=False, unique=True,
            ),
        ),
        migrations.AlterField(
            model_name="work", name="status",
            field=models.CharField(
                "статус", max_length=32, default="planned",
                choices=[
                    ("planned", "Запланирована"),
                    ("in_progress", "Выполняется"),
                    ("completed", "Завершена"),
                    ("cancelled", "Отменена"),
                ],
            ),
        ),
    ]
