import hmac
from datetime import UTC, datetime

from flask import Blueprint, jsonify, request
from sqlalchemy import select

from app.core.config import NOTIFICATION_WEBHOOK_SECRET
from app.core.database import SessionLocal
from app.core.security import require_admin
from app.models.customers import Customer
from app.models.notifications import NotificationOutbox
from app.services.notification_service import enqueue_notification, retry_notification
from app.utils.phone import normalize_kenyan_phone

notifications_bp = Blueprint("notifications", __name__, url_prefix="/api/notifications")


def notification_dict(notification: NotificationOutbox) -> dict:
    return {
        "id": notification.id,
        "channel": notification.channel,
        "recipient": notification.recipient,
        "body": notification.body,
        "status": notification.status,
        "attempts": notification.attempts,
        "provider_message_id": notification.provider_message_id,
        "delivered_at": notification.delivered_at.isoformat() if notification.delivered_at else None,
        "read_at": notification.read_at.isoformat() if notification.read_at else None,
        "sent_at": notification.sent_at.isoformat() if notification.sent_at else None,
        "next_attempt_at": notification.next_attempt_at.isoformat(),
        "last_error": notification.last_error,
    }


@notifications_bp.post("/consent")
def record_consent():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify(detail="A JSON object is required."), 422

    phone = normalize_kenyan_phone(body.get("phone")) if isinstance(body.get("phone"), str) else None
    opt_in = body.get("opt_in")
    source = body.get("source")
    if phone is None or not isinstance(opt_in, bool):
        return jsonify(detail="A Kenyan phone number and boolean opt_in value are required."), 422
    if source is not None and (not isinstance(source, str) or len(source.strip()) > 100):
        return jsonify(detail="Consent source must be 100 characters or fewer."), 422

    with SessionLocal() as db:
        customer = db.scalar(select(Customer).where(Customer.phone == phone))
        if customer is None:
            return jsonify(detail="Customer not found."), 404
        now = datetime.now(UTC)
        customer.marketing_opt_in = opt_in
        customer.consent_at = now if opt_in else None
        customer.unsubscribed_at = None if opt_in else now
        customer.consent_source = source.strip() if isinstance(source, str) and source.strip() else "consent_endpoint"
        db.commit()
        return jsonify({"phone": customer.phone, "marketing_opt_in": customer.marketing_opt_in, "unsubscribed_at": customer.unsubscribed_at.isoformat() if customer.unsubscribed_at else None})


@notifications_bp.post("/unsubscribe")
def unsubscribe():
    body = request.get_json(silent=True)
    phone = normalize_kenyan_phone(body.get("phone")) if isinstance(body, dict) and isinstance(body.get("phone"), str) else None
    if phone is None:
        return jsonify(detail="A Kenyan phone number is required."), 422

    with SessionLocal() as db:
        customer = db.scalar(select(Customer).where(Customer.phone == phone))
        if customer is None:
            return jsonify(detail="Customer not found."), 404
        now = datetime.now(UTC)
        customer.marketing_opt_in = False
        customer.consent_at = None
        customer.unsubscribed_at = now
        customer.consent_source = "stop_reply" if isinstance(body, dict) and str(body.get("source", "")).lower() == "stop_reply" else "unsubscribe_endpoint"
        db.commit()
        return jsonify({"phone": customer.phone, "marketing_opt_in": False, "unsubscribed_at": now.isoformat()})


@notifications_bp.post("")
@require_admin
def create_notification():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify(detail="A JSON object is required."), 422

    channel = body.get("channel")
    recipient = body.get("recipient")
    message = body.get("body")
    normalized_recipient = normalize_kenyan_phone(recipient) if isinstance(recipient, str) else None
    if channel not in {"email", "whatsapp"}:
        return jsonify(detail="Channel must be email or whatsapp."), 422
    if normalized_recipient is None and channel == "whatsapp":
        return jsonify(detail="A valid Kenyan WhatsApp number is required."), 422
    if not isinstance(message, str) or not 1 <= len(message.strip()) <= 4000:
        return jsonify(detail="Body must contain 1-4000 characters."), 422

    with SessionLocal() as db:
        if channel == "whatsapp":
            customer = db.scalar(select(Customer).where(Customer.phone == normalized_recipient))
            if customer and customer.unsubscribed_at:
                notification = enqueue_notification(db, channel=channel, recipient=normalized_recipient, body=message.strip())
                notification.status = "cancelled"
                notification.last_error = "Recipient has unsubscribed"
                db.commit()
                return jsonify(notification_dict(notification)), 201
        notification = enqueue_notification(db, channel=channel, recipient=recipient.strip(), body=message.strip())
        db.commit()
        return jsonify(notification_dict(notification)), 201


@notifications_bp.get("/admin")
@require_admin
def admin_notifications():
    with SessionLocal() as db:
        rows = db.scalars(select(NotificationOutbox).order_by(NotificationOutbox.created_at.desc(), NotificationOutbox.id.desc())).all()
        return jsonify([notification_dict(notification) for notification in rows])


@notifications_bp.patch("/<int:notification_id>/status")
@require_admin
def update_notification_status(notification_id: int):
    body = request.get_json(silent=True)
    status = body.get("status") if isinstance(body, dict) else None
    provider_message_id = body.get("provider_message_id") if isinstance(body, dict) else None
    if status not in {"pending", "sending", "sent", "delivered", "read", "failed", "cancelled"}:
        return jsonify(detail="Invalid notification status."), 422

    with SessionLocal() as db:
        notification = db.get(NotificationOutbox, notification_id)
        if notification is None:
            return jsonify(detail="Notification not found."), 404
        notification.status = status
        if isinstance(provider_message_id, str) and provider_message_id.strip():
            notification.provider_message_id = provider_message_id.strip()
        now = datetime.now(UTC)
        if status == "sent":
            notification.sent_at = now
        elif status == "delivered":
            notification.delivered_at = now
        elif status == "read":
            notification.read_at = now
        db.commit()
        return jsonify(notification_dict(notification))


@notifications_bp.post("/<int:notification_id>/retry")
@require_admin
def retry_notification_endpoint(notification_id: int):
    with SessionLocal() as db:
        notification = db.get(NotificationOutbox, notification_id)
        if notification is None:
            return jsonify(detail="Notification not found."), 404
        retry_notification(notification, "Manual retry requested")
        notification.status = "pending"
        notification.last_error = None
        db.commit()
        return jsonify(notification_dict(notification))


@notifications_bp.post("/webhook")
def notification_webhook():
    raw = request.get_data(cache=True)
    if NOTIFICATION_WEBHOOK_SECRET:
        signature = request.headers.get("X-Orchid-Signature", "")
        expected = hmac.new(NOTIFICATION_WEBHOOK_SECRET.encode("utf-8"), raw, "sha256").hexdigest()
        if not hmac.compare_digest(signature, expected):
            return jsonify(detail="Invalid webhook signature."), 401

    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify(detail="A JSON object is required."), 422

    provider_message_id = body.get("provider_message_id")
    event = body.get("event")
    if not isinstance(provider_message_id, str) or event not in {"sent", "delivered", "read", "failed"}:
        return jsonify(detail="A provider_message_id and supported event are required."), 422

    with SessionLocal() as db:
        notification = db.scalar(select(NotificationOutbox).where(NotificationOutbox.provider_message_id == provider_message_id))
        if notification is None:
            return jsonify(detail="Notification not found."), 404
        now = datetime.now(UTC)
        notification.status = event
        notification.last_error = body.get("error") if event == "failed" and isinstance(body.get("error"), str) else None
        if event == "sent":
            notification.sent_at = now
        elif event == "delivered":
            notification.delivered_at = now
        elif event == "read":
            notification.read_at = now
        db.commit()
        return jsonify(notification_dict(notification))
