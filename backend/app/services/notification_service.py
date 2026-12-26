from datetime import UTC, datetime, timedelta

from sqlalchemy import select

from app.models.customers import Customer
from app.models.notifications import NotificationOutbox


def enqueue_notification(db, *, channel: str, recipient: str, body: str, inquiry_id=None, order_request_id=None) -> NotificationOutbox:
    notification = NotificationOutbox(
        channel=channel,
        recipient=recipient,
        body=body,
        status="pending",
        attempts=0,
        next_attempt_at=datetime.now(UTC),
        inquiry_id=inquiry_id,
        order_request_id=order_request_id,
    )
    db.add(notification)
    db.flush()
    return notification


def customer_can_receive_marketing(db, phone: str) -> bool:
    customer = db.scalar(select(Customer).where(Customer.phone == phone))
    return bool(customer and customer.marketing_opt_in and customer.unsubscribed_at is None)


def claim_due_notification(db) -> NotificationOutbox | None:
    notification = db.scalar(
        select(NotificationOutbox)
        .where(
            NotificationOutbox.status.in_(["pending", "failed"]),
            NotificationOutbox.next_attempt_at <= datetime.now(UTC),
        )
        .order_by(NotificationOutbox.next_attempt_at, NotificationOutbox.id)
        .limit(1)
    )
    if notification is None:
        return None
    notification.status = "sending"
    notification.attempts += 1
    db.flush()
    return notification


def retry_notification(notification: NotificationOutbox, error: str) -> None:
    delay_seconds = min(300, 30 * (2 ** max(0, notification.attempts - 1)))
    notification.status = "failed"
    notification.last_error = error[:2000] if error else "Notification transport failed"
    notification.next_attempt_at = datetime.now(UTC) + timedelta(seconds=delay_seconds)
