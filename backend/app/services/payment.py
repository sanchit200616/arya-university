from uuid import uuid4

from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import Application, Payment


def create_order(db: Session, app: Application):
    """Create or return the current payment record.

    The public edition intentionally supports demo payments only. Repeated
    clicks are idempotent: a completed payment is never charged/recorded twice.
    """
    existing = (
        db.query(Payment)
        .filter(Payment.application_id == app.id)
        .order_by(Payment.id.desc())
        .first()
    )
    if existing and existing.status == "PAID":
        return existing

    order_id = f"ARYA_DEMO_{uuid4().hex[:16].upper()}"
    payment = Payment(
        application_id=app.id,
        order_id=order_id,
        amount=settings.application_fee,
        gateway="demo" if settings.demo_payment_mode else "configured",
        status="PAID" if settings.demo_payment_mode else "CREATED",
    )
    db.add(payment)
    if settings.demo_payment_mode:
        app.payment_status = "PAID"
    db.commit()
    db.refresh(payment)
    return payment
