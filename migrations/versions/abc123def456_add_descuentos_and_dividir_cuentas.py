"""Add descuentos and dividir cuentas

Revision ID: abc123def456
Revises: f0d06adda20d
Create Date: 2025-01-20 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'abc123def456'
down_revision = 'f0d06adda20d'
branch_labels = None
depends_on = None


def upgrade():
    # Agregar campos de descuento
    with op.batch_alter_table('pedidos', schema=None) as batch_op:
        batch_op.add_column(sa.Column('descuento_porcentaje', sa.Float(), nullable=True, server_default='0.0'))
        batch_op.add_column(sa.Column('descuento_monto', sa.Float(), nullable=True, server_default='0.0'))
        batch_op.add_column(sa.Column('es_cuenta_dividida', sa.Boolean(), nullable=True, server_default='0'))
        batch_op.add_column(sa.Column('pedido_padre_id', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('mesero_id', sa.Integer(), nullable=True))
        
        # Agregar foreign keys
        batch_op.create_foreign_key('fk_pedido_padre', 'pedidos', ['pedido_padre_id'], ['id'])
        batch_op.create_foreign_key('fk_pedido_mesero', 'usuarios', ['mesero_id'], ['id'])


def downgrade():
    with op.batch_alter_table('pedidos', schema=None) as batch_op:
        batch_op.drop_constraint('fk_pedido_mesero', type_='foreignkey')
        batch_op.drop_constraint('fk_pedido_padre', type_='foreignkey')
        batch_op.drop_column('mesero_id')
        batch_op.drop_column('pedido_padre_id')
        batch_op.drop_column('es_cuenta_dividida')
        batch_op.drop_column('descuento_monto')
        batch_op.drop_column('descuento_porcentaje')
