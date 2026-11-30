from importlib import import_module

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import IntegrityError

migration = import_module("migrations.versions.0002_exercise_review_schema")


def test_domain_migration_creates_tables_and_enforces_exercise_consistency() -> None:
    engine = create_engine("sqlite://")

    with engine.connect() as connection:
        connection.exec_driver_sql("PRAGMA foreign_keys=ON")
        with Operations.context(MigrationContext.configure(connection)):
            migration.upgrade()
        connection.commit()

        assert set(inspect(connection).get_table_names()) == {
            "exercises",
            "reference_answers",
            "rubric_items",
            "submission_rubric_matches",
            "submissions",
        }

        connection.execute(
            text(
                "INSERT INTO exercises (id, title, summary, source_code, difficulty) "
                "VALUES (1, 'Exercise one', 'Summary one', 'pass', 'easy'), "
                "(2, 'Exercise two', 'Summary two', 'pass', 'easy')"
            )
        )
        connection.execute(
            text(
                "INSERT INTO rubric_items "
                "(id, exercise_id, position, title, expected_observation) "
                "VALUES (1, 1, 0, 'Complexity', 'Recognizes the runtime')"
            )
        )
        connection.execute(
            text(
                "INSERT INTO submissions "
                "(id, exercise_id, explanation, optimization_proposal) "
                "VALUES (1, 2, 'Explains the submitted code', 'Proposes an improvement')"
            )
        )
        connection.commit()

        with pytest.raises(IntegrityError):
            connection.execute(
                text(
                    "INSERT INTO submission_rubric_matches "
                    "(submission_id, rubric_item_id, exercise_id) VALUES (1, 1, 2)"
                )
            )
        connection.rollback()

        with Operations.context(MigrationContext.configure(connection)):
            migration.downgrade()
        connection.commit()

        assert inspect(connection).get_table_names() == []

    engine.dispose()
