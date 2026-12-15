import os

from django.db import migrations

from common.migrations.helpers import PostgresOnlyRunSQL


class Migration(migrations.Migration):

    dependencies = [
        ("task_processor", "0016_add_task_locked_at"),
    ]

    operations = [
        PostgresOnlyRunSQL.from_sql_file(
            os.path.join(
                os.path.dirname(__file__),
                "sql",
                "0017_get_recurringtasks_to_process.sql",
            ),
            reverse_sql=os.path.join(
                os.path.dirname(__file__),
                "sql",
                "0015_get_recurringtasks_to_process.sql",
            ),
        ),
    ]
