from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, JSON, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.database import Base

def now(): return datetime.now(timezone.utc)

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(160))
    role: Mapped[str] = mapped_column(String(30), default="applicant")
    token_version: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    applications = relationship("Application", back_populates="user")

class Programme(Base):
    __tablename__ = "programmes"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    school: Mapped[str] = mapped_column(String(160), index=True)
    department: Mapped[str] = mapped_column(String(160))
    name: Mapped[str] = mapped_column(String(220))
    degree: Mapped[str] = mapped_column(String(120))
    duration_years: Mapped[float] = mapped_column(Float)
    fee_yearly: Mapped[int] = mapped_column(Integer)
    intake: Mapped[int] = mapped_column(Integer, default=60)
    min_percentage: Mapped[float] = mapped_column(Float, default=50)
    required_subjects: Mapped[str] = mapped_column(Text, default="")
    entrance: Mapped[str] = mapped_column(String(255), default="University Entrance Test")
    specialisations: Mapped[str] = mapped_column(Text, default="")
    outcomes: Mapped[str] = mapped_column(Text, default="")
    description: Mapped[str] = mapped_column(Text, default="")

class Application(Base):
    __tablename__ = "applications"
    id: Mapped[int] = mapped_column(primary_key=True)
    application_no: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    programme_id: Mapped[int] = mapped_column(ForeignKey("programmes.id"))
    status: Mapped[str] = mapped_column(String(40), default="Draft")
    academic_percentage: Mapped[float | None] = mapped_column(Float, nullable=True)
    subjects: Mapped[str] = mapped_column(Text, default="")
    scholarship_percent: Mapped[int] = mapped_column(Integer, default=0)
    profile_data: Mapped[dict] = mapped_column(JSON, default=dict)
    payment_status: Mapped[str] = mapped_column(String(30), default="PENDING")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now, onupdate=now)
    user = relationship("User", back_populates="applications")
    programme = relationship("Programme")
    documents = relationship("Document", back_populates="application", cascade="all, delete-orphan")

class Document(Base):
    __tablename__ = "documents"
    id: Mapped[int] = mapped_column(primary_key=True)
    application_id: Mapped[int] = mapped_column(ForeignKey("applications.id"))
    filename: Mapped[str] = mapped_column(String(255))
    document_type: Mapped[str] = mapped_column(String(80))
    size_bytes: Mapped[int] = mapped_column(Integer)
    verification_status: Mapped[str] = mapped_column(String(30), default="PENDING")
    scan_status: Mapped[str] = mapped_column(String(30), default="NOT_SCANNED")
    extracted_text: Mapped[str] = mapped_column(Text, default="")
    review_note: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    application = relationship("Application", back_populates="documents")

class Enquiry(Base):
    __tablename__ = "enquiries"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(160))
    email: Mapped[str] = mapped_column(String(255))
    phone: Mapped[str] = mapped_column(String(30))
    message: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class Payment(Base):
    __tablename__ = "payments"
    id: Mapped[int] = mapped_column(primary_key=True)
    application_id: Mapped[int] = mapped_column(ForeignKey("applications.id"))
    gateway: Mapped[str] = mapped_column(String(40), default="demo")
    order_id: Mapped[str] = mapped_column(String(100), unique=True)
    amount: Mapped[int] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(5), default="INR")
    status: Mapped[str] = mapped_column(String(30), default="CREATED")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)


class AuditEvent(Base):
    """Append-only application activity record for applicant/officer traceability."""
    __tablename__ = "audit_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    application_id: Mapped[int | None] = mapped_column(ForeignKey("applications.id"), nullable=True, index=True)
    actor_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    event_type: Mapped[str] = mapped_column(String(60), index=True)
    details: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, index=True)


class EligibilityPolicy(Base):
    """Versioned eligibility policy snapshots; only one may be active."""
    __tablename__ = "eligibility_policies"
    id: Mapped[int] = mapped_column(primary_key=True)
    version: Mapped[int] = mapped_column(Integer, unique=True)
    policy: Mapped[dict] = mapped_column(JSON, default=dict)
    active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class Notification(Base):
    __tablename__ = "notifications"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    title: Mapped[str] = mapped_column(String(180))
    message: Mapped[str] = mapped_column(Text)
    read: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, index=True)

class KnowledgeArticle(Base):
    __tablename__ = "knowledge_articles"
    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(220))
    category: Mapped[str] = mapped_column(String(80), index=True)
    content: Mapped[str] = mapped_column(Text)
    published: Mapped[bool] = mapped_column(Boolean, default=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now, onupdate=now)

class FacultyProfile(Base):
    __tablename__ = "faculty_profiles"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(160))
    designation: Mapped[str] = mapped_column(String(120))
    school: Mapped[str] = mapped_column(String(160), index=True)
    department: Mapped[str] = mapped_column(String(160))
    expertise: Mapped[str] = mapped_column(Text, default="")
    bio: Mapped[str] = mapped_column(Text, default="")
    is_demo: Mapped[bool] = mapped_column(Boolean, default=True)

class ResearchProject(Base):
    __tablename__ = "research_projects"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(220))
    centre: Mapped[str] = mapped_column(String(160))
    domain: Mapped[str] = mapped_column(String(100))
    summary: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(50), default="Proposed")
    is_demo: Mapped[bool] = mapped_column(Boolean, default=True)

class PlacementOutcome(Base):
    __tablename__ = "placement_outcomes"
    id: Mapped[int] = mapped_column(primary_key=True)
    programme_group: Mapped[str] = mapped_column(String(160))
    metric: Mapped[str] = mapped_column(String(100))
    value: Mapped[str] = mapped_column(String(160))
    reporting_period: Mapped[str] = mapped_column(String(80))
    is_demo: Mapped[bool] = mapped_column(Boolean, default=True)


class InstitutionalRecord(Base):
    """Configurable institutional content/workflow record for Arya University platform modules."""
    __tablename__ = "institutional_records"
    id: Mapped[int] = mapped_column(primary_key=True)
    module: Mapped[str] = mapped_column(String(40), index=True)
    title: Mapped[str] = mapped_column(String(220))
    status: Mapped[str] = mapped_column(String(40), default="Draft", index=True)
    data: Mapped[dict] = mapped_column(JSON, default=dict)
    published: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now, onupdate=now)


class Course(Base):
    __tablename__ = "courses"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(220))
    department: Mapped[str] = mapped_column(String(160), default="")
    credits: Mapped[int] = mapped_column(Integer, default=3)
    semester: Mapped[int] = mapped_column(Integer, default=1)
    published: Mapped[bool] = mapped_column(Boolean, default=True)

class GlobalCourseCatalogue(Base):
    """Global subject/pathway taxonomy; entries are not automatically accredited offerings."""
    __tablename__ = "global_course_catalogue"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(220), index=True)
    discipline: Mapped[str] = mapped_column(String(120), index=True)
    subdiscipline: Mapped[str] = mapped_column(String(160), default="")
    academic_level: Mapped[str] = mapped_column(String(60), default="All levels", index=True)
    credential_pathways: Mapped[str] = mapped_column(Text, default="")
    delivery_modes: Mapped[str] = mapped_column(String(160), default="On-campus|Online|Hybrid")
    languages: Mapped[str] = mapped_column(String(160), default="English")
    region_tags: Mapped[str] = mapped_column(String(255), default="Global")
    description: Mapped[str] = mapped_column(Text, default="")
    catalogue_status: Mapped[str] = mapped_column(String(40), default="taxonomy", index=True)
    verified_offering: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    published: Mapped[bool] = mapped_column(Boolean, default=True, index=True)


class GlobalCourseOffering(Base):
    """A provider-specific course instance, kept separate from the subject taxonomy."""
    __tablename__ = "global_course_offerings"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    taxonomy_code: Mapped[str | None] = mapped_column(ForeignKey("global_course_catalogue.code"), nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(220), index=True)
    discipline: Mapped[str] = mapped_column(String(120), index=True)
    subdiscipline: Mapped[str] = mapped_column(String(160), default="")
    provider_name: Mapped[str] = mapped_column(String(220), index=True)
    country_code: Mapped[str] = mapped_column(String(2), index=True)
    country_name: Mapped[str] = mapped_column(String(120))
    qualification_framework: Mapped[str] = mapped_column(String(180), default="")
    qualification_level: Mapped[str] = mapped_column(String(100), default="")
    credit_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    credit_system: Mapped[str] = mapped_column(String(100), default="")
    duration_text: Mapped[str] = mapped_column(String(120), default="")
    fee_amount: Mapped[float | None] = mapped_column(Float, nullable=True)
    fee_currency: Mapped[str] = mapped_column(String(3), default="")
    course_url: Mapped[str] = mapped_column(String(1000), default="")
    source_url: Mapped[str] = mapped_column(String(1000), default="")
    delivery_modes: Mapped[str] = mapped_column(String(160), default="")
    languages: Mapped[str] = mapped_column(String(160), default="")
    accreditation_body: Mapped[str] = mapped_column(String(220), default="")
    accreditation_reference: Mapped[str] = mapped_column(String(180), default="")
    provider_claimed_accreditation_status: Mapped[str] = mapped_column(String(100), default="", )
    accreditation_status: Mapped[str] = mapped_column(String(40), default="unverified", index=True)
    evidence_url: Mapped[str] = mapped_column(String(1000), default="")
    evidence_checked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    review_status: Mapped[str] = mapped_column(String(40), default="pending_review", index=True)
    verified_offering: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    submitted_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    reviewed_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    description: Mapped[str] = mapped_column(Text, default="")
    published: Mapped[bool] = mapped_column(Boolean, default=False, index=True)


class KnowledgeEmbedding(Base):
    """Versioned embedding cache for published knowledge articles."""
    __tablename__ = "knowledge_embeddings"
    id: Mapped[int] = mapped_column(primary_key=True)
    article_id: Mapped[int] = mapped_column(ForeignKey("knowledge_articles.id", ondelete="CASCADE"), unique=True, index=True)
    provider: Mapped[str] = mapped_column(String(60))
    model: Mapped[str] = mapped_column(String(120))
    vector: Mapped[list] = mapped_column(JSON)
    content_sha256: Mapped[str] = mapped_column(String(64), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    article = relationship("KnowledgeArticle")


class KnowledgeChunkEmbedding(Base):
    """Chunk-level vector cache with stable source provenance for retrieval."""
    __tablename__ = "knowledge_chunk_embeddings"
    id: Mapped[int] = mapped_column(primary_key=True)
    article_id: Mapped[int] = mapped_column(ForeignKey("knowledge_articles.id", ondelete="CASCADE"), index=True)
    chunk_index: Mapped[int] = mapped_column(Integer)
    chunk_text: Mapped[str] = mapped_column(Text)
    provider: Mapped[str] = mapped_column(String(60))
    model: Mapped[str] = mapped_column(String(120), index=True)
    vector: Mapped[list] = mapped_column(JSON)
    content_sha256: Mapped[str] = mapped_column(String(64), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    article = relationship("KnowledgeArticle")
    __table_args__ = (UniqueConstraint("article_id", "chunk_index", name="uq_knowledge_chunk_article_index"),)


class StudentEnrollment(Base):
    __tablename__ = "student_enrollments"
    id: Mapped[int] = mapped_column(primary_key=True)
    student_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), index=True)
    academic_term: Mapped[str] = mapped_column(String(40), default="2026-27")
    status: Mapped[str] = mapped_column(String(30), default="Enrolled")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    course = relationship("Course")

class AttendanceRecord(Base):
    __tablename__ = "attendance_records"
    id: Mapped[int] = mapped_column(primary_key=True)
    student_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), index=True)
    class_date: Mapped[str] = mapped_column(String(10), index=True)
    status: Mapped[str] = mapped_column(String(20), default="Present")
    marked_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class AssessmentRecord(Base):
    __tablename__ = "assessment_records"
    id: Mapped[int] = mapped_column(primary_key=True)
    student_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), index=True)
    assessment_name: Mapped[str] = mapped_column(String(160))
    score: Mapped[float] = mapped_column(Float)
    maximum_score: Mapped[float] = mapped_column(Float)
    published: Mapped[bool] = mapped_column(Boolean, default=False)
    recorded_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class StudentServiceRequest(Base):
    __tablename__ = "student_service_requests"
    id: Mapped[int] = mapped_column(primary_key=True)
    student_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    category: Mapped[str] = mapped_column(String(60))
    subject: Mapped[str] = mapped_column(String(180))
    description: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(30), default="Open")
    assigned_to_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now, onupdate=now)

class CareerOpportunity(Base):
    __tablename__ = "career_opportunities"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(220))
    organisation: Mapped[str] = mapped_column(String(180))
    opportunity_type: Mapped[str] = mapped_column(String(40), default="Internship")
    description: Mapped[str] = mapped_column(Text)
    application_url: Mapped[str] = mapped_column(String(500), default="")
    deadline: Mapped[str] = mapped_column(String(20), default="")
    published: Mapped[bool] = mapped_column(Boolean, default=False)
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)


class FacultyCourseAssignment(Base):
    __tablename__ = "faculty_course_assignments"
    id: Mapped[int] = mapped_column(primary_key=True)
    faculty_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), index=True)
    academic_term: Mapped[str] = mapped_column(String(40), default="2026-27")
    active: Mapped[bool] = mapped_column(Boolean, default=True)

class ParentStudentLink(Base):
    __tablename__ = "parent_student_links"
    id: Mapped[int] = mapped_column(primary_key=True)
    parent_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    student_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    relationship_label: Mapped[str] = mapped_column(String(40), default="Guardian")
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    consented_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    parent_consented_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    student_consented_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class TimetableEntry(Base):
    __tablename__ = "timetable_entries"
    id: Mapped[int] = mapped_column(primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), index=True)
    academic_term: Mapped[str] = mapped_column(String(40), default="2026-27")
    day_of_week: Mapped[int] = mapped_column(Integer)
    start_time: Mapped[str] = mapped_column(String(5))
    end_time: Mapped[str] = mapped_column(String(5))
    room: Mapped[str] = mapped_column(String(80), default="TBA")
    faculty_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)

class LMSResource(Base):
    __tablename__ = "lms_resources"
    id: Mapped[int] = mapped_column(primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), index=True)
    title: Mapped[str] = mapped_column(String(220))
    resource_type: Mapped[str] = mapped_column(String(40), default="Reading")
    resource_url: Mapped[str] = mapped_column(String(1000), default="")
    description: Mapped[str] = mapped_column(Text, default="")
    published: Mapped[bool] = mapped_column(Boolean, default=False)
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class LibraryItem(Base):
    __tablename__ = "library_items"
    id: Mapped[int] = mapped_column(primary_key=True)
    accession_no: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(240))
    author: Mapped[str] = mapped_column(String(180), default="")
    item_type: Mapped[str] = mapped_column(String(40), default="Book")
    total_copies: Mapped[int] = mapped_column(Integer, default=1)
    available_copies: Mapped[int] = mapped_column(Integer, default=1)

class LibraryLoan(Base):
    __tablename__ = "library_loans"
    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("library_items.id"), index=True)
    borrower_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    issued_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    due_at: Mapped[str] = mapped_column(String(20))
    returned_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="Issued")

class FeeAccount(Base):
    __tablename__ = "fee_accounts"
    id: Mapped[int] = mapped_column(primary_key=True)
    student_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    academic_term: Mapped[str] = mapped_column(String(40))
    fee_type: Mapped[str] = mapped_column(String(80))
    amount_due: Mapped[int] = mapped_column(Integer)
    amount_paid: Mapped[int] = mapped_column(Integer, default=0)
    due_date: Mapped[str] = mapped_column(String(20), default="")
    status: Mapped[str] = mapped_column(String(20), default="Due")


class ExamSchedule(Base):
    __tablename__ = "exam_schedules"
    id: Mapped[int] = mapped_column(primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), index=True)
    academic_term: Mapped[str] = mapped_column(String(40), default="2026-27", index=True)
    exam_name: Mapped[str] = mapped_column(String(180))
    exam_type: Mapped[str] = mapped_column(String(40), default="End Semester")
    exam_date: Mapped[str] = mapped_column(String(10), index=True)
    start_time: Mapped[str] = mapped_column(String(5))
    end_time: Mapped[str] = mapped_column(String(5))
    room: Mapped[str] = mapped_column(String(80), default="TBA")
    maximum_marks: Mapped[float] = mapped_column(Float, default=100)
    status: Mapped[str] = mapped_column(String(30), default="Scheduled")
    created_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    course = relationship("Course")

class FinalGrade(Base):
    __tablename__ = "final_grades"
    id: Mapped[int] = mapped_column(primary_key=True)
    student_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), index=True)
    academic_term: Mapped[str] = mapped_column(String(40), index=True)
    total_score: Mapped[float] = mapped_column(Float)
    maximum_score: Mapped[float] = mapped_column(Float, default=100)
    percentage: Mapped[float] = mapped_column(Float)
    letter_grade: Mapped[str] = mapped_column(String(3))
    grade_points: Mapped[float] = mapped_column(Float)
    credits_earned: Mapped[int] = mapped_column(Integer, default=0)
    result_status: Mapped[str] = mapped_column(String(20), default="Pass")
    published: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    recorded_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    course = relationship("Course")

class AcademicProgramRequirement(Base):
    __tablename__ = "academic_program_requirements"
    id: Mapped[int] = mapped_column(primary_key=True)
    programme_id: Mapped[int] = mapped_column(ForeignKey("programmes.id"), unique=True, index=True)
    minimum_credits: Mapped[int] = mapped_column(Integer, default=120)
    minimum_cgpa: Mapped[float] = mapped_column(Float, default=4.0)
    passing_grade_points: Mapped[float] = mapped_column(Float, default=4.0)
    required_course_codes: Mapped[list] = mapped_column(JSON, default=list)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now, onupdate=now)


class LMSAssignment(Base):
    __tablename__ = "lms_assignments"
    id: Mapped[int] = mapped_column(primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), index=True)
    title: Mapped[str] = mapped_column(String(220))
    instructions: Mapped[str] = mapped_column(Text, default="")
    due_at: Mapped[str] = mapped_column(String(40), default="")
    max_score: Mapped[float] = mapped_column(Float, default=100)
    published: Mapped[bool] = mapped_column(Boolean, default=False)
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class LMSSubmission(Base):
    __tablename__ = "lms_submissions"
    id: Mapped[int] = mapped_column(primary_key=True)
    assignment_id: Mapped[int] = mapped_column(ForeignKey("lms_assignments.id"), index=True)
    student_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    submission_text: Mapped[str] = mapped_column(Text, default="")
    submission_url: Mapped[str] = mapped_column(String(1000), default="")
    status: Mapped[str] = mapped_column(String(30), default="Submitted")
    score: Mapped[float | None] = mapped_column(Float, nullable=True)
    feedback: Mapped[str] = mapped_column(Text, default="")
    graded_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    submitted_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    graded_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

class LMSQuiz(Base):
    __tablename__ = "lms_quizzes"
    id: Mapped[int] = mapped_column(primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), index=True)
    title: Mapped[str] = mapped_column(String(220))
    instructions: Mapped[str] = mapped_column(Text, default="")
    questions: Mapped[list] = mapped_column(JSON, default=list)
    published: Mapped[bool] = mapped_column(Boolean, default=False)
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class LMSQuizAttempt(Base):
    __tablename__ = "lms_quiz_attempts"
    __table_args__ = (UniqueConstraint("quiz_id", "student_user_id", name="uq_quiz_attempt_student"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    quiz_id: Mapped[int] = mapped_column(ForeignKey("lms_quizzes.id"), index=True)
    student_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    answers: Mapped[dict] = mapped_column(JSON, default=dict)
    score: Mapped[float] = mapped_column(Float, default=0)
    maximum_score: Mapped[float] = mapped_column(Float, default=0)
    submitted_at: Mapped[datetime] = mapped_column(DateTime, default=now)


# V7 — institutional workflow, campus, research, quality and career domains
class WorkflowRequest(Base):
    __tablename__ = "workflow_requests"
    id: Mapped[int] = mapped_column(primary_key=True)
    requester_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    category: Mapped[str] = mapped_column(String(80), index=True)
    title: Mapped[str] = mapped_column(String(220))
    description: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(30), default="Submitted", index=True)
    priority: Mapped[str] = mapped_column(String(20), default="Normal")
    assigned_to_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    resolution_note: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now, onupdate=now)

class ResearchGrant(Base):
    __tablename__ = "research_grants"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(220))
    principal_investigator_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    sponsor: Mapped[str] = mapped_column(String(180), default="Internal demo sponsor")
    amount: Mapped[float] = mapped_column(Float, default=0)
    currency: Mapped[str] = mapped_column(String(5), default="INR")
    status: Mapped[str] = mapped_column(String(30), default="Proposed", index=True)
    start_date: Mapped[str] = mapped_column(String(10), default="")
    end_date: Mapped[str] = mapped_column(String(10), default="")
    is_demo: Mapped[bool] = mapped_column(Boolean, default=True)

class AccreditationEvidence(Base):
    __tablename__ = "accreditation_evidence"
    id: Mapped[int] = mapped_column(primary_key=True)
    framework: Mapped[str] = mapped_column(String(40), index=True)
    criterion: Mapped[str] = mapped_column(String(100), index=True)
    title: Mapped[str] = mapped_column(String(220))
    description: Mapped[str] = mapped_column(Text, default="")
    evidence_uri: Mapped[str] = mapped_column(String(1000), default="")
    owner_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(30), default="Draft", index=True)
    verified_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class HostelRoom(Base):
    __tablename__ = "hostel_rooms"
    id: Mapped[int] = mapped_column(primary_key=True)
    hostel: Mapped[str] = mapped_column(String(120), index=True)
    room_number: Mapped[str] = mapped_column(String(30))
    capacity: Mapped[int] = mapped_column(Integer, default=2)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    __table_args__ = (UniqueConstraint("hostel", "room_number", name="uq_hostel_room"),)

class HostelAllocation(Base):
    __tablename__ = "hostel_allocations"
    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("hostel_rooms.id"), index=True)
    student_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    status: Mapped[str] = mapped_column(String(30), default="Active", index=True)
    allocated_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    __table_args__ = (UniqueConstraint("student_user_id", "status", name="uq_student_hostel_status"),)

class TransportRoute(Base):
    __tablename__ = "transport_routes"
    id: Mapped[int] = mapped_column(primary_key=True)
    route_code: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(160))
    stops: Mapped[list] = mapped_column(JSON, default=list)
    capacity: Mapped[int] = mapped_column(Integer, default=40)
    active: Mapped[bool] = mapped_column(Boolean, default=True)

class TransportAssignment(Base):
    __tablename__ = "transport_assignments"
    id: Mapped[int] = mapped_column(primary_key=True)
    route_id: Mapped[int] = mapped_column(ForeignKey("transport_routes.id"), index=True)
    student_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    pickup_stop: Mapped[str] = mapped_column(String(180))
    status: Mapped[str] = mapped_column(String(30), default="Active")

class FacilityBooking(Base):
    __tablename__ = "facility_bookings"
    id: Mapped[int] = mapped_column(primary_key=True)
    facility: Mapped[str] = mapped_column(String(160), index=True)
    requester_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    start_at: Mapped[str] = mapped_column(String(40), index=True)
    end_at: Mapped[str] = mapped_column(String(40))
    purpose: Mapped[str] = mapped_column(String(500), default="")
    status: Mapped[str] = mapped_column(String(30), default="Pending", index=True)

class FacultyLeaveRequest(Base):
    __tablename__ = "faculty_leave_requests"
    id: Mapped[int] = mapped_column(primary_key=True)
    faculty_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    leave_type: Mapped[str] = mapped_column(String(60))
    start_date: Mapped[str] = mapped_column(String(10))
    end_date: Mapped[str] = mapped_column(String(10))
    reason: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(30), default="Pending", index=True)
    reviewed_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)

class EmployerOpportunity(Base):
    __tablename__ = "employer_opportunities"
    id: Mapped[int] = mapped_column(primary_key=True)
    employer: Mapped[str] = mapped_column(String(180), index=True)
    title: Mapped[str] = mapped_column(String(220))
    opportunity_type: Mapped[str] = mapped_column(String(40), default="Internship")
    description: Mapped[str] = mapped_column(Text, default="")
    eligibility: Mapped[dict] = mapped_column(JSON, default=dict)
    application_deadline: Mapped[str] = mapped_column(String(10), default="")
    status: Mapped[str] = mapped_column(String(30), default="Draft", index=True)
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

class OpportunityApplication(Base):
    __tablename__ = "opportunity_applications"
    id: Mapped[int] = mapped_column(primary_key=True)
    opportunity_id: Mapped[int] = mapped_column(ForeignKey("employer_opportunities.id"), index=True)
    student_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    resume_uri: Mapped[str] = mapped_column(String(1000), default="")
    status: Mapped[str] = mapped_column(String(30), default="Applied", index=True)
    applied_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    __table_args__ = (UniqueConstraint("opportunity_id", "student_user_id", name="uq_opportunity_student"),)

class DigitalCredential(Base):
    __tablename__ = "digital_credentials"
    id: Mapped[int] = mapped_column(primary_key=True)
    student_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    credential_type: Mapped[str] = mapped_column(String(60))
    title: Mapped[str] = mapped_column(String(220))
    credential_code: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    payload_hash: Mapped[str] = mapped_column(String(64))
    issued_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

class CourseOutcome(Base):
    """Outcome-based education mapping for a course."""
    __tablename__ = "course_outcomes"
    __table_args__ = (UniqueConstraint("course_id", "code", name="uq_course_outcome_code"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), index=True)
    code: Mapped[str] = mapped_column(String(40))
    description: Mapped[str] = mapped_column(Text)
    target_percentage: Mapped[float] = mapped_column(Float, default=60.0)
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class CourseOutcomeResult(Base):
    """Evidence-backed attainment observation for a student and course outcome."""
    __tablename__ = "course_outcome_results"
    __table_args__ = (UniqueConstraint("outcome_id", "student_user_id", "assessment_ref", name="uq_outcome_student_assessment"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    outcome_id: Mapped[int] = mapped_column(ForeignKey("course_outcomes.id"), index=True)
    student_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    assessment_ref: Mapped[str] = mapped_column(String(100))
    score_percentage: Mapped[float] = mapped_column(Float)
    recorded_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class AdvisingPlan(Base):
    """Human-reviewed academic support plan; recommendations are not automated decisions."""
    __tablename__ = "advising_plans"
    id: Mapped[int] = mapped_column(primary_key=True)
    student_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    title: Mapped[str] = mapped_column(String(180))
    observations: Mapped[list] = mapped_column(JSON, default=list)
    actions: Mapped[list] = mapped_column(JSON, default=list)
    status: Mapped[str] = mapped_column(String(30), default="Open")
    review_date: Mapped[str] = mapped_column(String(10), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class WorkflowDefinition(Base):
    """Configurable workflow template with a constrained, auditable step list."""
    __tablename__ = "workflow_definitions"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(60), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(180))
    description: Mapped[str] = mapped_column(Text, default="")
    steps: Mapped[list] = mapped_column(JSON, default=list)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class WorkflowRun(Base):
    __tablename__ = "workflow_runs"
    id: Mapped[int] = mapped_column(primary_key=True)
    definition_id: Mapped[int] = mapped_column(ForeignKey("workflow_definitions.id"), index=True)
    requester_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    current_step: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(30), default="In Progress")
    form_data: Mapped[dict] = mapped_column(JSON, default=dict)
    history: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now, onupdate=now)


# V9 — institutional governance, procurement, research outputs and risk controls
class ProcurementVendor(Base):
    __tablename__ = "procurement_vendors"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(180), index=True)
    vendor_code: Mapped[str] = mapped_column(String(60), unique=True, index=True)
    contact_email: Mapped[str] = mapped_column(String(255), default="")
    category: Mapped[str] = mapped_column(String(100), default="General")
    status: Mapped[str] = mapped_column(String(30), default="Pending", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    order_number: Mapped[str] = mapped_column(String(60), unique=True, index=True)
    vendor_id: Mapped[int] = mapped_column(ForeignKey("procurement_vendors.id"), index=True)
    department: Mapped[str] = mapped_column(String(160))
    description: Mapped[str] = mapped_column(Text)
    amount: Mapped[float] = mapped_column(Float)
    ordered_quantity: Mapped[float] = mapped_column(Float, default=1.0)
    currency: Mapped[str] = mapped_column(String(5), default="INR")
    status: Mapped[str] = mapped_column(String(30), default="Draft", index=True)
    requested_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    approved_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=now, onupdate=now)

class ResearchPublication(Base):
    __tablename__ = "research_publications"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(300))
    publication_type: Mapped[str] = mapped_column(String(60), default="Journal article")
    venue: Mapped[str] = mapped_column(String(220), default="")
    doi: Mapped[str] = mapped_column(String(180), default="", index=True)
    publication_year: Mapped[int] = mapped_column(Integer)
    owner_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    status: Mapped[str] = mapped_column(String(30), default="Submitted", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class InstitutionalRisk(Base):
    __tablename__ = "institutional_risks"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(220))
    domain: Mapped[str] = mapped_column(String(80), index=True)
    description: Mapped[str] = mapped_column(Text, default="")
    likelihood: Mapped[int] = mapped_column(Integer, default=1)
    impact: Mapped[int] = mapped_column(Integer, default=1)
    mitigation: Mapped[str] = mapped_column(Text, default="")
    owner_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    status: Mapped[str] = mapped_column(String(30), default="Open", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class PolicyAcknowledgement(Base):
    __tablename__ = "policy_acknowledgements"
    __table_args__ = (UniqueConstraint("policy_code", "policy_version", "user_id", name="uq_policy_ack_user_version"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    policy_code: Mapped[str] = mapped_column(String(80), index=True)
    policy_version: Mapped[str] = mapped_column(String(40))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    acknowledged_at: Mapped[datetime] = mapped_column(DateTime, default=now)


# V9.1 — controlled finance, procurement lifecycle and governance evidence
class GovernanceAuditLog(Base):
    __tablename__ = "governance_audit_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    actor_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    action: Mapped[str] = mapped_column(String(100), index=True)
    entity_type: Mapped[str] = mapped_column(String(80), index=True)
    entity_id: Mapped[str] = mapped_column(String(80), default="")
    details: Mapped[dict] = mapped_column(JSON, default=dict)
    previous_hash: Mapped[str] = mapped_column(String(64), default="")
    entry_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, index=True)

class FinanceBudget(Base):
    __tablename__ = "finance_budgets"
    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(60), unique=True, index=True)
    department: Mapped[str] = mapped_column(String(160), index=True)
    fiscal_year: Mapped[str] = mapped_column(String(20), index=True)
    allocated_amount: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(30), default="Active")
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class FinanceJournal(Base):
    __tablename__ = "finance_journals"
    id: Mapped[int] = mapped_column(primary_key=True)
    journal_number: Mapped[str] = mapped_column(String(60), unique=True, index=True)
    description: Mapped[str] = mapped_column(String(500))
    currency: Mapped[str] = mapped_column(String(5), default="INR")
    status: Mapped[str] = mapped_column(String(20), default="Posted")
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    posted_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class FinanceJournalLine(Base):
    __tablename__ = "finance_journal_lines"
    id: Mapped[int] = mapped_column(primary_key=True)
    journal_id: Mapped[int] = mapped_column(ForeignKey("finance_journals.id"), index=True)
    account_code: Mapped[str] = mapped_column(String(40), index=True)
    account_name: Mapped[str] = mapped_column(String(160))
    debit: Mapped[float] = mapped_column(Float, default=0)
    credit: Mapped[float] = mapped_column(Float, default=0)
    department: Mapped[str] = mapped_column(String(160), default="")

class ProcurementDueDiligence(Base):
    __tablename__ = "procurement_due_diligence"
    id: Mapped[int] = mapped_column(primary_key=True)
    vendor_id: Mapped[int] = mapped_column(ForeignKey("procurement_vendors.id"), index=True)
    check_type: Mapped[str] = mapped_column(String(80))
    result: Mapped[str] = mapped_column(String(30))
    reference: Mapped[str] = mapped_column(String(180), default="")
    reviewer_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    reviewed_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class ProcurementReceipt(Base):
    __tablename__ = "procurement_receipts"
    id: Mapped[int] = mapped_column(primary_key=True)
    purchase_order_id: Mapped[int] = mapped_column(ForeignKey("purchase_orders.id"), index=True)
    received_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    quantity_received: Mapped[float] = mapped_column(Float)
    notes: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(30), default="Recorded")
    received_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class ProcurementInvoice(Base):
    __tablename__ = "procurement_invoices"
    id: Mapped[int] = mapped_column(primary_key=True)
    invoice_number: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    purchase_order_id: Mapped[int] = mapped_column(ForeignKey("purchase_orders.id"), index=True)
    vendor_id: Mapped[int] = mapped_column(ForeignKey("procurement_vendors.id"), index=True)
    invoice_amount: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(30), default="Pending Match")
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class AIQualityEvaluation(Base):
    __tablename__ = "ai_quality_evaluations"
    id: Mapped[int] = mapped_column(primary_key=True)
    evaluation_suite: Mapped[str] = mapped_column(String(100), index=True)
    metric: Mapped[str] = mapped_column(String(100))
    score: Mapped[float] = mapped_column(Float)
    sample_size: Mapped[int] = mapped_column(Integer)
    evaluator_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)


# V9.2 — institutional chart of accounts and AI retrieval observability
class ChartOfAccount(Base):
    __tablename__ = "chart_of_accounts"
    id: Mapped[int] = mapped_column(primary_key=True)
    account_code: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    account_name: Mapped[str] = mapped_column(String(160))
    account_type: Mapped[str] = mapped_column(String(30), index=True)
    normal_balance: Mapped[str] = mapped_column(String(10))
    parent_code: Mapped[str] = mapped_column(String(40), default="")
    active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class AIRetrievalEvent(Base):
    __tablename__ = "ai_retrieval_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    actor_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    query_hash: Mapped[str] = mapped_column(String(64), index=True)
    result_count: Mapped[int] = mapped_column(Integer, default=0)
    top_score: Mapped[float] = mapped_column(Float, default=0)
    retrieval_version: Mapped[str] = mapped_column(String(30), default="hybrid-v1")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, index=True)


class ProcurementPayment(Base):
    __tablename__ = "procurement_payments"
    id: Mapped[int] = mapped_column(primary_key=True)
    invoice_id: Mapped[int] = mapped_column(ForeignKey("procurement_invoices.id"), index=True)
    payment_reference: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    amount: Mapped[float] = mapped_column(Float)
    payment_method: Mapped[str] = mapped_column(String(40), default="Bank transfer")
    status: Mapped[str] = mapped_column(String(30), default="Recorded")
    recorded_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    recorded_at: Mapped[datetime] = mapped_column(DateTime, default=now)


# Public demonstration extensions — governance controls, tendering, contracts and reconciliation
class GovernanceControl(Base):
    __tablename__ = "governance_controls"
    id: Mapped[int] = mapped_column(primary_key=True)
    control_code: Mapped[str] = mapped_column(String(60), unique=True, index=True)
    domain: Mapped[str] = mapped_column(String(80), index=True)
    title: Mapped[str] = mapped_column(String(220))
    description: Mapped[str] = mapped_column(Text, default="")
    owner_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    frequency: Mapped[str] = mapped_column(String(40), default="Quarterly")
    status: Mapped[str] = mapped_column(String(30), default="Active")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class GovernanceFinding(Base):
    __tablename__ = "governance_findings"
    id: Mapped[int] = mapped_column(primary_key=True)
    control_id: Mapped[int] = mapped_column(ForeignKey("governance_controls.id"), index=True)
    finding_code: Mapped[str] = mapped_column(String(60), unique=True, index=True)
    severity: Mapped[str] = mapped_column(String(20), default="Medium")
    description: Mapped[str] = mapped_column(Text)
    remediation_owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    due_date: Mapped[str] = mapped_column(String(20), default="")
    status: Mapped[str] = mapped_column(String(30), default="Open")
    closure_evidence: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class ProcurementTender(Base):
    __tablename__ = "procurement_tenders"
    id: Mapped[int] = mapped_column(primary_key=True)
    tender_number: Mapped[str] = mapped_column(String(60), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(220))
    scope: Mapped[str] = mapped_column(Text)
    budget_amount: Mapped[float] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(5), default="INR")
    closing_date: Mapped[str] = mapped_column(String(30))
    status: Mapped[str] = mapped_column(String(30), default="Open")
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    awarded_vendor_id: Mapped[int | None] = mapped_column(ForeignKey("procurement_vendors.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class ProcurementBid(Base):
    __tablename__ = "procurement_bids"
    id: Mapped[int] = mapped_column(primary_key=True)
    tender_id: Mapped[int] = mapped_column(ForeignKey("procurement_tenders.id"), index=True)
    vendor_id: Mapped[int] = mapped_column(ForeignKey("procurement_vendors.id"), index=True)
    quoted_amount: Mapped[float] = mapped_column(Float)
    technical_score: Mapped[float] = mapped_column(Float, default=0)
    commercial_score: Mapped[float] = mapped_column(Float, default=0)
    evaluation_notes: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(30), default="Submitted")
    submitted_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    __table_args__ = (UniqueConstraint("tender_id", "vendor_id", name="uq_tender_vendor_bid"),)

class ProcurementContract(Base):
    __tablename__ = "procurement_contracts"
    id: Mapped[int] = mapped_column(primary_key=True)
    contract_number: Mapped[str] = mapped_column(String(60), unique=True, index=True)
    vendor_id: Mapped[int] = mapped_column(ForeignKey("procurement_vendors.id"), index=True)
    purchase_order_id: Mapped[int | None] = mapped_column(ForeignKey("purchase_orders.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(220))
    contract_value: Mapped[float] = mapped_column(Float)
    start_date: Mapped[str] = mapped_column(String(20))
    end_date: Mapped[str] = mapped_column(String(20))
    renewal_notice_days: Mapped[int] = mapped_column(Integer, default=90)
    status: Mapped[str] = mapped_column(String(30), default="Draft")
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class FinanceBankLine(Base):
    __tablename__ = "finance_bank_lines"
    id: Mapped[int] = mapped_column(primary_key=True)
    bank_account_code: Mapped[str] = mapped_column(String(40), index=True)
    statement_reference: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    transaction_date: Mapped[str] = mapped_column(String(20))
    description: Mapped[str] = mapped_column(String(300), default="")
    amount: Mapped[float] = mapped_column(Float)
    direction: Mapped[str] = mapped_column(String(10))
    status: Mapped[str] = mapped_column(String(30), default="Unmatched")
    matched_journal_number: Mapped[str] = mapped_column(String(60), default="")
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class AIBenchmarkCase(Base):
    __tablename__ = "ai_benchmark_cases"
    id: Mapped[int] = mapped_column(primary_key=True)
    suite: Mapped[str] = mapped_column(String(100), index=True)
    case_code: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    question: Mapped[str] = mapped_column(Text)
    expected_source: Mapped[str] = mapped_column(String(240), default="")
    expected_answer: Mapped[str] = mapped_column(Text, default="")
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class AIBenchmarkRun(Base):
    __tablename__ = "ai_benchmark_runs"
    id: Mapped[int] = mapped_column(primary_key=True)
    suite: Mapped[str] = mapped_column(String(100), index=True)
    case_code: Mapped[str] = mapped_column(String(80), index=True)
    answer_text: Mapped[str] = mapped_column(Text, default="")
    citation_present: Mapped[bool] = mapped_column(Boolean, default=False)
    grounded: Mapped[bool] = mapped_column(Boolean, default=False)
    abstained_correctly: Mapped[bool] = mapped_column(Boolean, default=False)
    latency_ms: Mapped[int] = mapped_column(Integer, default=0)
    evaluator_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

class UserMFA(Base):
    __tablename__ = 'user_mfa'
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), primary_key=True)
    secret: Mapped[str] = mapped_column(Text)
    enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    last_step: Mapped[int] = mapped_column(Integer, default=-1)
