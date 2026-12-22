"""Generate immutable schema declarations for the two new additive migrations, without DB access."""

from pathlib import Path

from sqlalchemy import UniqueConstraint

from app.models import (
    CollaborationArtifact,
    CollaborationAudio,
    CollaborationConsent,
    CollaborationJob,
    NegotiationMessage,
    NegotiationOffer,
    NegotiationRoom,
)


def freeze(revision, previous, models):
    if (Path("/out") / (revision + ".py")).exists():
        raise RuntimeError(
            "This migration is frozen. Add a new migration instead of regenerating history."
        )
    lines = [
        '"""Add private collaboration tables; preserve data on rollback."""',
        "import sqlalchemy as sa",
        "from alembic import op",
        "",
        f"revision = {revision!r}",
        f"down_revision = {previous!r}",
        "",
        "def upgrade():",
        "    existing = set(sa.inspect(op.get_bind()).get_table_names())",
    ]
    for model in models:
        table = model.__table__
        lines += [
            f"    if {table.name!r} not in existing:",
            f"        op.create_table({table.name!r},",
        ]
        for column in table.columns:
            args = [repr(column.name), "sa." + repr(column.type)]
            args += [
                "sa.ForeignKey(" + repr(fk.target_fullname) + ")"
                for fk in column.foreign_keys
            ]
            args += [
                f"primary_key={column.primary_key!r}",
                f"nullable={column.nullable!r}",
            ]
            lines += ["            sa.Column(" + ", ".join(args) + "),"]
        for constraint in sorted(
            (c for c in table.constraints if isinstance(c, UniqueConstraint)),
            key=lambda c: str(c.name),
        ):
            fields = ", ".join(repr(c.name) for c in constraint.columns)
            lines += [
                f"            sa.UniqueConstraint({fields}, name={constraint.name!r}),"
            ]
        lines += ["        )"]
        for index in sorted(table.indexes, key=lambda i: i.name):
            fields = [c.name for c in index.columns]
            lines += [
                f"        op.create_index({index.name!r}, {table.name!r}, {fields!r}, unique={index.unique!r})"
            ]
    lines += [
        "",
        "",
        "def downgrade():",
        "    # Never delete correspondence, original transcripts or approvals during application rollback.",
        "    pass",
        "",
    ]
    (Path("/out") / (revision + ".py")).write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    freeze(
        "0009_negotiation",
        "0008_commerce",
        [NegotiationRoom, NegotiationMessage, NegotiationOffer],
    )
    freeze(
        "0010_collaboration",
        "0009_negotiation",
        [
            CollaborationConsent,
            CollaborationArtifact,
            CollaborationAudio,
            CollaborationJob,
        ],
    )
