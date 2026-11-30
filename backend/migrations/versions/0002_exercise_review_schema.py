"""Create exercise, rubric, answer, and submission tables.

Revision ID: 0002_exercise_review_schema
Revises: 0001_initial_schema
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002_exercise_review_schema"
down_revision: str | Sequence[str] | None = "0001_initial_schema"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "exercises",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("source_code", sa.Text(), nullable=False),
        sa.Column("difficulty", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_exercises"),
    )
    op.create_table(
        "rubric_items",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("exercise_id", sa.Integer(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("expected_observation", sa.Text(), nullable=False),
        sa.CheckConstraint("position >= 0", name="ck_rubric_items_position_nonnegative"),
        sa.ForeignKeyConstraint(
            ["exercise_id"],
            ["exercises.id"],
            name="fk_rubric_items_exercise_id_exercises",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_rubric_items"),
        sa.UniqueConstraint("exercise_id", "position", name="uq_rubric_items_exercise_position"),
        sa.UniqueConstraint("id", "exercise_id", name="uq_rubric_items_id_exercise"),
    )
    op.create_table(
        "reference_answers",
        sa.Column("exercise_id", sa.Integer(), nullable=False),
        sa.Column("explanation", sa.Text(), nullable=False),
        sa.Column("optimization_proposal", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(
            ["exercise_id"],
            ["exercises.id"],
            name="fk_reference_answers_exercise_id_exercises",
        ),
        sa.PrimaryKeyConstraint("exercise_id", name="pk_reference_answers"),
    )
    op.create_table(
        "submissions",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("exercise_id", sa.Integer(), nullable=False),
        sa.Column("explanation", sa.Text(), nullable=False),
        sa.Column("optimization_proposal", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["exercise_id"],
            ["exercises.id"],
            name="fk_submissions_exercise_id_exercises",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_submissions"),
        sa.UniqueConstraint("id", "exercise_id", name="uq_submissions_id_exercise"),
    )
    op.create_index(
        "ix_submissions_exercise_id_created_at",
        "submissions",
        ["exercise_id", "created_at"],
    )
    op.create_table(
        "submission_rubric_matches",
        sa.Column("submission_id", sa.Integer(), nullable=False),
        sa.Column("rubric_item_id", sa.Integer(), nullable=False),
        sa.Column("exercise_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["rubric_item_id", "exercise_id"],
            ["rubric_items.id", "rubric_items.exercise_id"],
            name="fk_submission_rubric_matches_item_exercise",
        ),
        sa.ForeignKeyConstraint(
            ["submission_id", "exercise_id"],
            ["submissions.id", "submissions.exercise_id"],
            name="fk_submission_rubric_matches_submission_exercise",
        ),
        sa.PrimaryKeyConstraint(
            "submission_id",
            "rubric_item_id",
            name="pk_submission_rubric_matches",
        ),
    )


def downgrade() -> None:
    op.drop_table("submission_rubric_matches")
    op.drop_index("ix_submissions_exercise_id_created_at", table_name="submissions")
    op.drop_table("submissions")
    op.drop_table("reference_answers")
    op.drop_table("rubric_items")
    op.drop_table("exercises")
