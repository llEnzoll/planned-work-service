from django.db import migrations, models
from django.db.models import F


def move_user_content_type(apps, schema_editor):
    content_types = apps.get_model(
        "contenttypes", "ContentType",
    ).objects.using(schema_editor.connection.alias)
    if not content_types.filter(app_label="users", model="user").exists():
        content_types.filter(app_label="auth", model="user").update(
            app_label="users",
        )


def add_display_names(apps, schema_editor):
    users = apps.get_model("users", "User").objects.using(
        schema_editor.connection.alias,
    )
    users.update(display_name=F("first_name"))


class Migration(migrations.Migration):
    dependencies = [("users", "0001_initial")]

    operations = [
        migrations.AddField(
            model_name="user",
            name="display_name",
            field=models.CharField(
                "имя для отображения", max_length=150, default="",
            ),
            preserve_default=False,
        ),
        migrations.RunPython(add_display_names, migrations.RunPython.noop),
        migrations.RunPython(move_user_content_type, migrations.RunPython.noop),
    ]
