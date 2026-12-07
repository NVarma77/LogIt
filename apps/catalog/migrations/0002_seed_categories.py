from django.db import migrations

CATEGORIES = ["Movies", "Books", "Food", "Places", "Games"]


def seed(apps, schema_editor):
    Category = apps.get_model("catalog", "Category")
    for name in CATEGORIES:
        Category.objects.get_or_create(name=name)


def unseed(apps, schema_editor):
    apps.get_model("catalog", "Category").objects.filter(name__in=CATEGORIES).delete()


class Migration(migrations.Migration):
    dependencies = [("catalog", "0001_initial")]

    operations = [migrations.RunPython(seed, unseed)]
