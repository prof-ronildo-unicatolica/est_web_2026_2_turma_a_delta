"""impede sobreposicao de reservas

Revision ID: f53573a65dc7
Revises: a1b2c3d4e5f6
Create Date: 2026-12-04 01:00:48.615257

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f53573a65dc7'
down_revision: Union[str, None] = 'a1b2c3d4e5f6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None



from alembic import op


def upgrade() -> None:
    # Necessária para permitir igualdade de UUID na GiST.
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")

    # Impede períodos sobrepostos para o mesmo quarto.
    # Reservas canceladas não participam da restrição.
    op.execute("""
        ALTER TABLE reservas
        ADD CONSTRAINT ex_reservas_quarto_periodo
        EXCLUDE USING gist (
            quarto_id WITH =,
            daterange(data_checkin, data_checkout, '[)') WITH &&
        )
        WHERE (status IN ('Pendente', 'Confirmada'))
    """)


def downgrade() -> None:
    op.execute("""
        ALTER TABLE reservas
        DROP CONSTRAINT IF EXISTS ex_reservas_quarto_periodo
    """)

    