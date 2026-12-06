from alembic import op
import sqlalchemy as sa
revision='a91c7d202611'
down_revision='f3b8d1a6c902'
branch_labels=None
depends_on=None
def upgrade():
    op.create_table('user_mfa',sa.Column('user_id',sa.Integer(),sa.ForeignKey('users.id',ondelete='CASCADE'),primary_key=True),sa.Column('secret',sa.Text(),nullable=False),sa.Column('enabled',sa.Boolean(),nullable=False),sa.Column('last_step',sa.Integer(),nullable=False))
def downgrade(): op.drop_table('user_mfa')
