from django.conf import settings
from django.db import migrations, models
from django.db.migrations.state import ModelState, ProjectState


def _legacy_story_model(apps):
    current_story = apps.get_model("stories", "Story")
    state = ModelState.from_model(current_story)
    state.fields["author"] = models.CharField(max_length=100)
    legacy_state = ProjectState()
    legacy_state.add_model(state)
    return current_story, state.render(legacy_state.apps)


def repair_author_column(apps, schema_editor):
    connection = schema_editor.connection
    Story = apps.get_model("stories", "Story")
    alias = connection.alias

    with connection.cursor() as cursor:
        columns = {
            column.name
            for column in connection.introspection.get_table_description(
                cursor, Story._meta.db_table
            )
        }

    if "author_id" in columns:
        return
    if "author" not in columns:
        raise RuntimeError("Story table has neither an author nor author_id column.")

    User = apps.get_model(*settings.AUTH_USER_MODEL.split("."))
    current_story, legacy_story_model = _legacy_story_model(apps)

    for story in legacy_story_model.objects.using(alias).only("pk", "author").iterator():
        try:
            user = User.objects.using(alias).get(username=story.author)
        except User.DoesNotExist as error:
            raise RuntimeError(
                f"Cannot map the author for story {story.pk} to a user."
            ) from error
        legacy_story_model.objects.using(alias).filter(pk=story.pk).update(
            author=str(user.pk)
        )

    schema_editor.alter_field(
        legacy_story_model,
        legacy_story_model._meta.get_field("author"),
        current_story._meta.get_field("author"),
        strict=True,
    )


def restore_author_column(apps, schema_editor):
    connection = schema_editor.connection
    Story = apps.get_model("stories", "Story")
    alias = connection.alias

    with connection.cursor() as cursor:
        columns = {
            column.name
            for column in connection.introspection.get_table_description(
                cursor, Story._meta.db_table
            )
        }

    if "author" in columns:
        return
    if "author_id" not in columns:
        raise RuntimeError("Story table has neither an author nor author_id column.")

    User = apps.get_model(*settings.AUTH_USER_MODEL.split("."))
    _, legacy_story_model = _legacy_story_model(apps)
    schema_editor.alter_field(
        Story,
        Story._meta.get_field("author"),
        legacy_story_model._meta.get_field("author"),
        strict=True,
    )

    for story in legacy_story_model.objects.using(alias).only("pk", "author").iterator():
        try:
            user = User.objects.using(alias).get(pk=int(story.author))
        except (User.DoesNotExist, ValueError) as error:
            raise RuntimeError(
                f"Cannot restore the author for story {story.pk}."
            ) from error
        legacy_story_model.objects.using(alias).filter(pk=story.pk).update(
            author=user.username
        )


class Migration(migrations.Migration):
    dependencies = [
        ("stories", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RunPython(repair_author_column, restore_author_column),
    ]
