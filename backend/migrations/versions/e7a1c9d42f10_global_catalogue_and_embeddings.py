"""global academic taxonomy and semantic knowledge embeddings"""
from alembic import op
import sqlalchemy as sa

revision = "e7a1c9d42f10"
down_revision = "d004389e5000"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        "global_course_catalogue",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(length=80), nullable=False),
        sa.Column("title", sa.String(length=220), nullable=False),
        sa.Column("discipline", sa.String(length=120), nullable=False),
        sa.Column("subdiscipline", sa.String(length=160), nullable=False, server_default=""),
        sa.Column("academic_level", sa.String(length=60), nullable=False, server_default="All levels"),
        sa.Column("credential_pathways", sa.Text(), nullable=False, server_default=""),
        sa.Column("delivery_modes", sa.String(length=160), nullable=False, server_default="On-campus|Online|Hybrid"),
        sa.Column("languages", sa.String(length=160), nullable=False, server_default="English"),
        sa.Column("region_tags", sa.String(length=255), nullable=False, server_default="Global"),
        sa.Column("description", sa.Text(), nullable=False, server_default=""),
        sa.Column("catalogue_status", sa.String(length=40), nullable=False, server_default="taxonomy"),
        sa.Column("verified_offering", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("published", sa.Boolean(), nullable=False, server_default=sa.true()),
    )
    op.create_index("ix_global_course_catalogue_code", "global_course_catalogue", ["code"], unique=True)
    op.create_index("ix_global_course_catalogue_title", "global_course_catalogue", ["title"])
    op.create_index("ix_global_course_catalogue_discipline", "global_course_catalogue", ["discipline"])
    op.create_index("ix_global_course_catalogue_academic_level", "global_course_catalogue", ["academic_level"])
    op.create_index("ix_global_course_catalogue_catalogue_status", "global_course_catalogue", ["catalogue_status"])
    op.create_index("ix_global_course_catalogue_verified_offering", "global_course_catalogue", ["verified_offering"])
    op.create_index("ix_global_course_catalogue_published", "global_course_catalogue", ["published"])
    op.create_table(
        "knowledge_embeddings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("article_id", sa.Integer(), sa.ForeignKey("knowledge_articles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("provider", sa.String(length=60), nullable=False),
        sa.Column("model", sa.String(length=120), nullable=False),
        sa.Column("vector", sa.JSON(), nullable=False),
        sa.Column("content_sha256", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("article_id"),
    )
    op.create_index("ix_knowledge_embeddings_article_id", "knowledge_embeddings", ["article_id"])
    op.create_index("ix_knowledge_embeddings_content_sha256", "knowledge_embeddings", ["content_sha256"])

def downgrade():
    op.drop_index("ix_knowledge_embeddings_content_sha256", table_name="knowledge_embeddings")
    op.drop_index("ix_knowledge_embeddings_article_id", table_name="knowledge_embeddings")
    op.drop_table("knowledge_embeddings")
    for name in ("published", "verified_offering", "catalogue_status", "academic_level", "discipline", "title", "code"):
        op.drop_index(f"ix_global_course_catalogue_{name}", table_name="global_course_catalogue")
    op.drop_table("global_course_catalogue")
