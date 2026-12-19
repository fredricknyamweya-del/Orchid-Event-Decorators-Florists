from datetime import UTC, datetime

from flask import Blueprint, jsonify, request
from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import require_admin
from app.models.reviews import Review

reviews_bp = Blueprint("reviews", __name__, url_prefix="/api/reviews")


def review_dict(review: Review) -> dict:
	return {
		"id": review.id,
		"name": review.display_name,
		"rating": review.rating,
		"text": review.comment,
		"status": review.status,
		"created_at": review.created_at.isoformat(),
	}


def validate_review(body):
	if not isinstance(body, dict):
		return None, [{"field": "body", "message": "A JSON object is required."}]

	name = body.get("name")
	rating = body.get("rating")
	comment = body.get("comment")
	errors = []

	if not isinstance(name, str) or not 2 <= len(name.strip()) <= 60:
		errors.append({"field": "name", "message": "Use 2-60 characters."})
	if isinstance(rating, bool) or not isinstance(rating, int) or not 1 <= rating <= 5:
		errors.append({"field": "rating", "message": "Choose a rating from 1 to 5."})
	if not isinstance(comment, str) or not 10 <= len(comment.strip()) <= 1000:
		errors.append({"field": "comment", "message": "Use 10-1000 characters."})

	if errors:
		return None, errors
	return {"name": name.strip(), "rating": rating, "comment": comment.strip()}, None


def validation_error(details):
	message = "Review data failed validation."
	return jsonify(
		error={"code": "validation_error", "message": message, "details": details},
		detail=message,
	), 422


@reviews_bp.get("")
def public_reviews():
	with SessionLocal() as db:
		records = db.scalars(
			select(Review)
			.where(Review.status == "approved", Review.deleted_at.is_(None))
			.order_by(Review.created_at.desc(), Review.id.desc())
		).all()
		return jsonify([review_dict(review) for review in records])


@reviews_bp.post("")
def submit_review():
	review_data, errors = validate_review(request.get_json(silent=True))
	if errors:
		return validation_error(errors)

	with SessionLocal() as db:
		review = Review(
			display_name=review_data["name"],
			rating=review_data["rating"],
			comment=review_data["comment"],
			status="pending",
			source="website",
		)
		db.add(review)
		db.commit()
		return jsonify({"id": review.id, "status": review.status}), 201


@reviews_bp.get("/admin")
@require_admin
def admin_reviews():
	with SessionLocal() as db:
		records = db.scalars(
			select(Review)
			.where(Review.deleted_at.is_(None))
			.order_by(Review.created_at.desc(), Review.id.desc())
		).all()
		return jsonify([review_dict(review) for review in records])


@reviews_bp.patch("/<int:review_id>")
@require_admin
def moderate_review(review_id: int):
	body = request.get_json(silent=True)
	status = body.get("status") if isinstance(body, dict) else None
	if status not in {"approved", "rejected"}:
		return validation_error([
			{"field": "status", "message": "Choose approved or rejected."}
		])

	with SessionLocal() as db:
		review = db.scalar(
			select(Review).where(
				Review.id == review_id,
				Review.deleted_at.is_(None),
			)
		)
		if review is None:
			return jsonify(detail="Review not found."), 404

		review.status = status
		review.moderated_at = datetime.now(UTC)
		db.commit()
		return jsonify(review_dict(review))
