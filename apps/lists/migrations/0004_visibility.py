from django.db import migrations, models


def copy_is_public(apps, schema_editor):
    # Everything else keeps the default, private.
    apps.get_model("lists", "List").objects.filter(is_public=True).update(visibility="public")


def copy_back(apps, schema_editor):
    # Friends-only lists become private, so undoing this never shows a list to more people.
    apps.get_model("lists", "List").objects.filter(visibility="public").update(is_public=True)


class Migration(migrations.Migration):

    dependencies = [
        ('lists', '0003_to_try'),
    ]

    operations = [
        migrations.AddField(
            model_name='list',
            name='visibility',
            field=models.CharField(choices=[('private', 'Private'), ('friends', 'Friends only'), ('public', 'Public')], default='private', max_length=7),
        ),
        migrations.RunPython(copy_is_public, copy_back),
        migrations.RemoveField(
            model_name='list',
            name='is_public',
        ),
    ]
