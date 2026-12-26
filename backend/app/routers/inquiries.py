from datetime import UTC, date, datetime

from flask import Blueprint, g, jsonify, request
from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import require_admin
from app.models.customers import Customer, Inquiry, InquiryNote
from app.utils.phone import normalize_kenyan_phone
from app.services.notification_service import enqueue_notification

inquiries_bp = Blueprint("inquiries", __name__, url_prefix="/api/inquiries")


def inquiry_dict(inquiry: Inquiry, customer: Customer) -> dict:
	return {
		"id": inquiry.id,
		"name": customer.full_name,
		"phone": customer.phone,
		"email": customer.email,
		"occasion": inquiry.preferences.partition("\n")[0].removeprefix("Occasion: "),
		"event_date": inquiry.event_date.isoformat() if inquiry.event_date else None,
		"venue": inquiry.venue,
		"preferences": inquiry.preferences,
		"details": inquiry.details,
		"status": inquiry.status,
		"assigned_admin_id": inquiry.assigned_admin_id,
		"created_at": inquiry.created_at.isoformat(),
	}


def validate_inquiry(body):
	if not isinstance(body, dict):
		return None, [{"field": "body", "message": "A JSON object is required."}]

	errors = []
	name = body.get("name")
	phone = body.get("phone")
	email = body.get("email")
	occasion = body.get("occasion")
	event_date = body.get("event_date")
	venue = body.get("venue")
	details = body.get("details")
	preferences = body.get("preferences", "")
	marketing_opt_in = body.get("marketing_opt_in", False)

	if not isinstance(name, str) or not 2 <= len(name.strip()) <= 100:
		errors.append({"field": "name", "message": "Use 2-100 characters."})
	normalized_phone = normalize_kenyan_phone(phone) if isinstance(phone, str) else None
	if normalized_phone is None:
		errors.append({"field": "phone", "message": "Enter a valid Kenyan phone number."})
	if email is not None and (not isinstance(email, str) or len(email.strip()) > 254):
		errors.append({"field": "email", "message": "Use a valid email address up to 254 characters."})
	if not isinstance(occasion, str) or not 2 <= len(occasion.strip()) <= 60:
		errors.append({"field": "occasion", "message": "Choose an occasion."})
	if event_date is not None:
		try:
			event_date = date.fromisoformat(event_date)
		except (TypeError, ValueError):
			errors.append({"field": "event_date", "message": "Use a valid date."})
	if not isinstance(venue, str) or not 1 <= len(venue.strip()) <= 200:
		errors.append({"field": "venue", "message": "Use 1-200 characters."})
	if not isinstance(details, str) or not 5 <= len(details.strip()) <= 2000:
		errors.append({"field": "details", "message": "Use 5-2000 characters."})
	if not isinstance(preferences, str) or len(preferences.strip()) > 1000:
		errors.append({"field": "preferences", "message": "Use at most 1000 characters."})
	if not isinstance(marketing_opt_in, bool):
		errors.append({"field": "marketing_opt_in", "message": "Marketing opt-in must be true or false."})

	if errors:
		return None, errors
	return {
		"name": name.strip(),
		"phone": normalized_phone,
		"email": email.strip() or None if isinstance(email, str) else None,
		"occasion": occasion.strip(),
		"event_date": event_date,
		"venue": venue.strip(),
		"details": details.strip(),
		"preferences": preferences.strip(),
		"marketing_opt_in": marketing_opt_in,
	}, None


def validation_error(details):
	message = "Inquiry data failed validation."
	return jsonify(
		error={"code": "validation_error", "message": message, "details": details},
		detail=message,
	), 422


@inquiries_bp.post("")
def submit_inquiry():
	inquiry_data, errors = validate_inquiry(request.get_json(silent=True))
	if errors:
		return validation_error(errors)

	with SessionLocal() as db:
		customer = db.scalar(select(Customer).where(Customer.phone == inquiry_data["phone"]))
		if customer is None:
			customer = Customer(
				full_name=inquiry_data["name"],
				phone=inquiry_data["phone"],
				email=inquiry_data["email"],
			)
			db.add(customer)
			db.flush()
		else:
			customer.full_name = inquiry_data["name"]
			customer.email = inquiry_data["email"]

		now = datetime.now(UTC)
		if inquiry_data["marketing_opt_in"]:
			customer.marketing_opt_in = True
			customer.consent_at = now
			customer.unsubscribed_at = None
			customer.consent_source = "inquiry_form"
		else:
			customer.marketing_opt_in = False

		preference_lines = [f"Occasion: {inquiry_data['occasion']}"]
		if inquiry_data["preferences"]:
			preference_lines.append(inquiry_data["preferences"])
		inquiry = Inquiry(
			customer_id=customer.id,
			event_date=inquiry_data["event_date"],
			venue=inquiry_data["venue"],
			preferences="\n".join(preference_lines),
			details=inquiry_data["details"],
			status="new",
		)
		db.add(inquiry)
		db.commit()

		with SessionLocal() as alert_db:
			enqueue_notification(
				alert_db,
				channel="whatsapp",
				recipient=inquiry_data["phone"],
				body=f"New inquiry received for {inquiry_data['occasion']}.",
				inquiry_id=inquiry.id,
			)
			alert_db.commit()
		return jsonify({"id": inquiry.id, "status": inquiry.status}), 201


@inquiries_bp.get("/admin")
@require_admin
def admin_inquiries():
	with SessionLocal() as db:
		rows = db.execute(
			select(Inquiry, Customer)
			.join(Customer, Customer.id == Inquiry.customer_id)
			.order_by(Inquiry.created_at.desc(), Inquiry.id.desc())
		).all()
		return jsonify([inquiry_dict(inquiry, customer) for inquiry, customer in rows])


@inquiries_bp.patch("/<int:inquiry_id>")
@require_admin
def update_inquiry_status(inquiry_id: int):
	body = request.get_json(silent=True)
	status = body.get("status") if isinstance(body, dict) else None
	assigned_admin_id = body.get("assigned_admin_id") if isinstance(body, dict) else None
	if status is not None and status not in {"new","contacted","closed"}:
		return validation_error([{"field": "status", "message": "Choose new, contacted or closed."}])
	if assigned_admin_id is not None and (isinstance(assigned_admin_id, bool) or not isinstance(assigned_admin_id, int)):
		return validation_error([{"field": "assigned_admin_id", "message": "Choose a valid admin."}])

	with SessionLocal() as db:
		inquiry = db.get(Inquiry, inquiry_id)
		if inquiry is None:
			return jsonify(detail="Inquiry not found."), 404
		if status is not None:
			inquiry.status = status
			inquiry.closed_at = datetime.now(UTC) if status == "closed" else None
		if assigned_admin_id is not None:
			inquiry.assigned_admin_id = assigned_admin_id
		db.commit()
		customer = db.get(Customer, inquiry.customer_id)

		if status is not None:
			with SessionLocal() as alert_db:
				enqueue_notification(
					alert_db,
					channel="whatsapp",
					recipient=customer.phone,
					body=f"Your inquiry status is now: {status}.",
					inquiry_id=inquiry.id,
				)
				alert_db.commit()
		return jsonify(inquiry_dict(inquiry, customer))


@inquiries_bp.get("/<int:inquiry_id>/notes")
@require_admin
def list_inquiry_notes(inquiry_id: int):
	with SessionLocal() as db:
		inquiry = db.get(Inquiry, inquiry_id)
		if inquiry is None:
			return jsonify(detail="Inquiry not found."), 404
		notes = db.scalars(
			select(InquiryNote).where(InquiryNote.inquiry_id == inquiry_id).order_by(InquiryNote.created_at.desc(), InquiryNote.id.desc())
		).all()
		return jsonify([
			{"id": note.id, "note": note.note, "admin_id": note.admin_id, "created_at": note.created_at.isoformat()}
			for note in notes
		])


@inquiries_bp.post("/<int:inquiry_id>/notes")
@require_admin
def add_inquiry_note(inquiry_id: int):
	body = request.get_json(silent=True)
	note_text = body.get("note") if isinstance(body, dict) else None
	if not isinstance(note_text, str) or not 1 <= len(note_text.strip()) <= 2000:
		return validation_error([{"field": "note", "message": "Use 1-2000 characters."}])

	with SessionLocal() as db:
		if db.get(Inquiry, inquiry_id) is None:
			return jsonify(detail="Inquiry not found."), 404
		note = InquiryNote(
			inquiry_id=inquiry_id,
			admin_id=getattr(g, "current_admin_id", None),
			note=note_text.strip(),
		)
		db.add(note)
		db.commit()
		return jsonify({"id": note.id, "note": note.note, "admin_id": note.admin_id, "created_at": note.created_at.isoformat()}), 201
