import os

from django.db import migrations, models

from common.migrations.helpers import PostgresOnlyRunSQL


class Migration(migrations.Migration):

    dependencies = [
        ("task_processor", "0015_add_is_disabled"),
    ]

    operations = [
        migrations.AddField(
            model_name="task",
            name="locked_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        # Give tasks that are already locked a lock time, so they can be reclaimed
        PostgresOnlyRunSQL(
            "UPDATE task_processor_task SET locked_at = NOW() "
            "WHERE is_locked = TRUE AND completed = FALSE AND locked_at IS NULL",
            reverse_sql=migrations.RunSQL.noop,
        ),
        PostgresOnlyRunSQL.from_sql_file(
            os.path.join(
                os.path.dirname(__file__),
                "sql",
                "0016_get_tasks_to_process.sql",
            ),
            reverse_sql=os.path.join(
                os.path.dirname(__file__),
                "sql",
                "0011_get_tasks_to_process.sql",
            ),
        ),
    ]
