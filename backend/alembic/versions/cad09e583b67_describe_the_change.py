
"""describe the change

Revision ID: cad09e583b67
Revises: 3c42b151a6f0
Create Date: 2026-10-27 05:59:55.783556

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'cad09e583b67'
down_revision: Union[str, Sequence[str], None] = '3c42b151a6f0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    # Update invitations columns
    op.alter_column(
        'invitations',
        'full_name',
        existing_type=sa.VARCHAR(length=120),
        type_=sa.String(length=255),
        existing_nullable=False
    )

    op.alter_column(
        'invitations',
        'token_hash',
        existing_type=sa.VARCHAR(length=64),
        type_=sa.String(length=255),
        existing_nullable=False
    )

    # Update tenant index
    op.drop_constraint(
        op.f('tenants_name_key'),
        'tenants',
        type_='unique'
    )

    op.create_index(
        op.f('ix_tenants_name'),
        'tenants',
        ['name'],
        unique=True
    )

    # Update ticket index
    op.drop_index(
        op.f('ix_tickets_tenant_status'),
        table_name='tickets'
    )

    op.create_index(
        op.f('ix_tickets_tenant_id'),
        'tickets',
        ['tenant_id'],
        unique=False
    )

    # Add the missing full_name column to users
    op.add_column(
        'users',
        sa.Column('full_name', sa.String(length=120), nullable=True)
    )

    # Populate existing users before making the column mandatory
    op.execute("""
        UPDATE users
        SET full_name = COALESCE(
            NULLIF(LEFT(split_part(email, '@', 1), 120), ''),
            'User'
        )
        WHERE full_name IS NULL
    """)

    op.alter_column(
        'users',
        'full_name',
        existing_type=sa.VARCHAR(length=120),
        nullable=False
    )

    # Update users email index
    op.drop_constraint(
        op.f('users_email_key'),
        'users',
        type_='unique'
    )

    op.create_index(
        op.f('ix_users_email'),
        'users',
        ['email'],
        unique=True
    )


def downgrade() -> None:
    """Downgrade schema."""

    # Restore users email constraint
    op.drop_index(
        op.f('ix_users_email'),
        table_name='users'
    )

    op.create_unique_constraint(
        op.f('users_email_key'),
        'users',
        ['email'],
        postgresql_nulls_not_distinct=False
    )

    # Remove the column added by this migration
    op.drop_column('users', 'full_name')

    # Restore ticket index
    op.drop_index(
        op.f('ix_tickets_tenant_id'),
        table_name='tickets'
    )

    op.create_index(
        op.f('ix_tickets_tenant_status'),
        'tickets',
        ['tenant_id', 'status'],
        unique=False
    )

    # Restore tenant unique constraint
    op.drop_index(
        op.f('ix_tenants_name'),
        table_name='tenants'
    )

    op.create_unique_constraint(
        op.f('tenants_name_key'),
        'tenants',
        ['name'],
        postgresql_nulls_not_distinct=False
    )

    # Restore invitations columns
    op.alter_column(
        'invitations',
        'token_hash',
        existing_type=sa.String(length=255),
        type_=sa.VARCHAR(length=64),
        existing_nullable=False
    )

    op.alter_column(
        'invitations',
        'full_name',
        existing_type=sa.String(length=255),
        type_=sa.VARCHAR(length=120),
        existing_nullable=False
    )
