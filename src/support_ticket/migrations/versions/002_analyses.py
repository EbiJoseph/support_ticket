from alembic import op
import sqlalchemy as sa
revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None 

def upgrade():
  op.create_table(
    "support_ticket_analysis",
  sa.Column("analysis_id", sa.String(40), primary_key=True),
  sa.Column("ticket_id", sa.String(40), sa.ForeignKey("support_tickets.ticket_id"), nullable=False),
  sa.Column("suspected_cause", sa.Text(), nullable=False),
  sa.Column("recommended_steps", sa.JSON(), nullable=False),
  sa.Column("evidence", sa.JSON(), nullable=False),
  sa.Column("limitations", sa.JSON(), nullable=False),
  sa.Column("status", sa.String(10), nullable=False),
  sa.Column("model", sa.String(200), nullable=False),
  sa.Column("prompt_version", sa.String(20), nullable=False),
  sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
  sa.CheckConstraint("status IN ('PENDING', 'APPROVED', 'REJECTED')", name="ck_analysis_status"),
  )
  op.create_index("ix_support_ticket_analysis_ticket_id", "support_ticket_analysis", ["ticket_id"])

def downgrade():
  op.drop_index("ix_support_ticket_analysis_ticket_id", table_name="support_ticket_analysis")
  op.drop_table("support_ticket_analysis")