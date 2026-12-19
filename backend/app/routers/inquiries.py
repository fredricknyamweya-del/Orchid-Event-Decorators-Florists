from datetime import date

from flask import Blueprint, jsonify, request
from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import require_admin
from app.models.customers import Customer, Inquiry
from app.utils.phone import normalize_kenyan_phone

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
	if status not in {"new", "contacted", "closed"}:
		return validation_error([{"field": "status", "message": "Choose new, contacted or closed."}])

	with SessionLocal() as db:
		inquiry = db.get(Inquiry, inquiry_id)
		if inquiry is None:
			return jsonify(detail="Inquiry not found."), 404
		inquiry.status = status
		inquiry.closed_at = __import__("datetime").datetime.now(__import__("datetime").UTC) if status == "closed" else None
		db.commit()
		customer = db.get(Customer, inquiry.customer_id)
		return jsonify(inquiry_dict(inquiry, customer))
