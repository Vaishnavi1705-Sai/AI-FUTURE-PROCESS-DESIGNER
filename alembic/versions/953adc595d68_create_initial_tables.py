"""create initial tables

Revision ID: 953adc595d68
Revises:
Create Date: 2026-08-15 17:05:30.478781

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '953adc595d68'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create initial database tables."""

    # Patients
    op.create_table(
        'patients',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('phone', sa.String(length=20), nullable=False),
        sa.Column('date_of_birth', sa.Date(), nullable=True),
        sa.Column('gender', sa.String(length=20), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('phone')
    )

    op.create_index(
        op.f('ix_patients_id'),
        'patients',
        ['id'],
        unique=False
    )

    # Hospitals
    op.create_table(
        'hospitals',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=200), nullable=False),
        sa.Column('location', sa.String(length=300), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_index(
        op.f('ix_hospitals_id'),
        'hospitals',
        ['id'],
        unique=False
    )

    # Doctors
    op.create_table(
        'doctors',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('specialization', sa.String(length=150), nullable=True),
        sa.Column('hospital_id', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(
            ['hospital_id'],
            ['hospitals.id']
        ),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_index(
        op.f('ix_doctors_id'),
        'doctors',
        ['id'],
        unique=False
    )

    # Visits
    op.create_table(
        'visits',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('visit_date', sa.Date(), nullable=False),
        sa.Column('current_problem', sa.Text(), nullable=True),
        sa.Column('medical_history', sa.Text(), nullable=True),
        sa.Column('tests', sa.Text(), nullable=True),
        sa.Column('reports', sa.Text(), nullable=True),
        sa.Column('medications', sa.Text(), nullable=True),
        sa.Column('follow_up', sa.Text(), nullable=True),
        sa.Column('patient_id', sa.Integer(), nullable=False),
        sa.Column('hospital_id', sa.Integer(), nullable=False),
        sa.Column('doctor_id', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(
            ['patient_id'],
            ['patients.id']
        ),
        sa.ForeignKeyConstraint(
            ['hospital_id'],
            ['hospitals.id']
        ),
        sa.ForeignKeyConstraint(
            ['doctor_id'],
            ['doctors.id']
        ),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_index(
        op.f('ix_visits_id'),
        'visits',
        ['id'],
        unique=False
    )


def downgrade() -> None:
    """Drop initial database tables."""

    op.drop_index(
        op.f('ix_visits_id'),
        table_name='visits'
    )
    op.drop_table('visits')

    op.drop_index(
        op.f('ix_doctors_id'),
        table_name='doctors'
    )
    op.drop_table('doctors')

    op.drop_index(
        op.f('ix_hospitals_id'),
        table_name='hospitals'
    )
    op.drop_table('hospitals')

    op.drop_index(
        op.f('ix_patients_id'),
        table_name='patients'
    )
    op.drop_table('patients')