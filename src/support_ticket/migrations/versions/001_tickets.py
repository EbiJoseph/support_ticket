from alembic import op
import sqlalchemy as sa

revision = "001"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
  op.create_table("support_tickets",
                  sa.Column("ticket_id", sa.String(length=40), primary_key=True),
                  sa.Column("title", sa.String(length=200), nullable=False),
                  sa.Column("description", sa.Text(), nullable=False),
                  sa.Column("impact", sa.Integer(), nullable=False),
                  sa.Column("urgency", sa.Integer(), nullable=False),
                  sa.Column("status", sa.String(length=10), nullable=False),
                  sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
                  sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
                  sa.CheckConstraint("impact BETWEEN 1 AND 3", name="ck_impack"),
                  sa.CheckConstraint("urgency BETWEEN 1 AND 3", name="ck_urgency"),
                  sa.CheckConstraint("status IN ('OPEN', 'CLOSED')", name="ck_ticket_status"),
                  )
  op.create_index("ix_support_tickets_status", "support_tickets", ["status"])

  def downgrade():
    op.drop_index("ix_support_tickets_status", table_name="support_tickets")
    op.drop_table("support_tickets")