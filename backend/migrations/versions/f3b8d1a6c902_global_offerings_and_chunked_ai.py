"""provider offering metadata and chunked knowledge retrieval"""
from alembic import op
import sqlalchemy as sa

revision = "f3b8d1a6c902"
down_revision = "e7a1c9d42f10"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "knowledge_chunk_embeddings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("article_id", sa.Integer(), sa.ForeignKey("knowledge_articles.id", ondelete="CASCADE"), nullable=False),
        sa.Column("chunk_index", sa.Integer(), nullable=False),
        sa.Column("chunk_text", sa.Text(), nullable=False),
        sa.Column("provider", sa.String(60), nullable=False),
        sa.Column("model", sa.String(120), nullable=False),
        sa.Column("vector", sa.JSON(), nullable=False),
        sa.Column("content_sha256", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("article_id", "chunk_index", name="uq_knowledge_chunk_article_index"),
    )
    op.create_index("ix_knowledge_chunk_embeddings_article_id", "knowledge_chunk_embeddings", ["article_id"])
    op.create_index("ix_knowledge_chunk_embeddings_model", "knowledge_chunk_embeddings", ["model"])
    op.create_index("ix_knowledge_chunk_embeddings_content_sha256", "knowledge_chunk_embeddings", ["content_sha256"])
    op.create_table(
        "global_course_offerings",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(80), nullable=False),
        sa.Column("taxonomy_code", sa.String(80), sa.ForeignKey("global_course_catalogue.code"), nullable=True),
        sa.Column("title", sa.String(220), nullable=False),
        sa.Column("discipline", sa.String(120), nullable=False),
        sa.Column("subdiscipline", sa.String(160), nullable=False, server_default=""),
        sa.Column("provider_name", sa.String(220), nullable=False),
        sa.Column("country_code", sa.String(2), nullable=False),
        sa.Column("country_name", sa.String(120), nullable=False),
        sa.Column("qualification_framework", sa.String(180), nullable=False, server_default=""),
        sa.Column("qualification_level", sa.String(100), nullable=False, server_default=""),
        sa.Column("credit_value", sa.Float(), nullable=True),
        sa.Column("credit_system", sa.String(100), nullable=False, server_default=""),
        sa.Column("duration_text", sa.String(120), nullable=False, server_default=""),
        sa.Column("fee_amount", sa.Float(), nullable=True),
        sa.Column("fee_currency", sa.String(3), nullable=False, server_default=""),
        sa.Column("course_url", sa.String(1000), nullable=False, server_default=""),
        sa.Column("source_url", sa.String(1000), nullable=False, server_default=""),
        sa.Column("provider_claimed_accreditation_status", sa.String(100), nullable=False, server_default=""),
        sa.Column("delivery_modes", sa.String(160), nullable=False, server_default=""),
        sa.Column("languages", sa.String(160), nullable=False, server_default=""),
        sa.Column("accreditation_body", sa.String(220), nullable=False, server_default=""),
        sa.Column("accreditation_reference", sa.String(180), nullable=False, server_default=""),
        sa.Column("accreditation_status", sa.String(40), nullable=False, server_default="unverified"),
        sa.Column("evidence_url", sa.String(1000), nullable=False, server_default=""),
        sa.Column("evidence_checked_at", sa.DateTime(), nullable=True),
        sa.Column("review_status", sa.String(40), nullable=False, server_default="pending_review"),
        sa.Column("verified_offering", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("submitted_by_user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("reviewed_by_user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("description", sa.Text(), nullable=False, server_default=""),
        sa.Column("published", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.create_index("ix_global_course_offerings_code", "global_course_offerings", ["code"], unique=True)
    op.create_index("ix_global_course_offerings_taxonomy_code", "global_course_offerings", ["taxonomy_code"])
    op.create_index("ix_global_course_offerings_title", "global_course_offerings", ["title"])
    op.create_index("ix_global_course_offerings_discipline", "global_course_offerings", ["discipline"])
    op.create_index("ix_global_course_offerings_provider_name", "global_course_offerings", ["provider_name"])
    op.create_index("ix_global_course_offerings_country_code", "global_course_offerings", ["country_code"])
    op.create_index("ix_global_course_offerings_accreditation_status", "global_course_offerings", ["accreditation_status"])
    op.create_index("ix_global_course_offerings_review_status", "global_course_offerings", ["review_status"])
    op.create_index("ix_global_course_offerings_verified_offering", "global_course_offerings", ["verified_offering"])
    op.create_index("ix_global_course_offerings_published", "global_course_offerings", ["published"])


def downgrade():
    for name in ("published", "verified_offering", "review_status", "accreditation_status", "country_code", "provider_name", "discipline", "title", "taxonomy_code", "code"):
        op.drop_index(f"ix_global_course_offerings_{name}", table_name="global_course_offerings")
    op.drop_table("global_course_offerings")
    op.drop_index("ix_knowledge_chunk_embeddings_content_sha256", table_name="knowledge_chunk_embeddings")
    op.drop_index("ix_knowledge_chunk_embeddings_model", table_name="knowledge_chunk_embeddings")
    op.drop_index("ix_knowledge_chunk_embeddings_article_id", table_name="knowledge_chunk_embeddings")
    op.drop_table("knowledge_chunk_embeddings")
