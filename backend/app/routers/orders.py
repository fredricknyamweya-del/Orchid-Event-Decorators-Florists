from flask import Blueprint, jsonify, request
from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import require_admin
from app.models.business import DeliveryArea
from app.models.catalogue import Product
from app.models.customers import Customer
from app.models.orders import OrderRequest, OrderRequestItem
from app.utils.phone import normalize_kenyan_phone
from app.services.notification_service import enqueue_notification

orders_bp = Blueprint("orders", __name__, url_prefix="/api/orders")


@orders_bp.get("/delivery-areas")
def list_delivery_areas():
	with SessionLocal() as db:
		areas = db.scalars(
			select(DeliveryArea)
			.where(DeliveryArea.is_active.is_(True))
			.order_by(DeliveryArea.sort_order, DeliveryArea.name)
		).all()
		return jsonify([
			{"name": area.name, "fee_kes": area.fee_kes}
			for area in areas
		])


def validate_order(body):
	if not isinstance(body, dict):
		return None, [{"field": "body", "message": "A JSON object is required."}]

	errors = []
	name = body.get("name")
	phone = body.get("phone")
	delivery_area = body.get("delivery_area")
	card_message = body.get("card_message")
	delivery_address = body.get("delivery_address")
	items = body.get("items")
	marketing_opt_in = body.get("marketing_opt_in", False)

	if not isinstance(name, str) or not 2 <= len(name.strip()) <= 100:
		errors.append({"field": "name", "message": "Use 2-100 characters."})
	normalized_phone = normalize_kenyan_phone(phone) if isinstance(phone, str) else None
	if normalized_phone is None:
		errors.append({"field": "phone", "message": "Enter a valid Kenyan phone number."})
	if not isinstance(delivery_area, str) or not 2 <= len(delivery_area.strip()) <= 80:
		errors.append({"field": "delivery_area", "message": "Choose a delivery area."})
	if card_message is not None and (
		not isinstance(card_message, str) or len(card_message.strip()) > 300
	):
		errors.append({"field": "card_message", "message": "Use at most 300 characters."})
	if delivery_address is not None and (
		not isinstance(delivery_address, str) or len(delivery_address.strip()) > 300
	):
		errors.append({"field": "delivery_address", "message": "Use at most 300 characters."})
	if not isinstance(marketing_opt_in, bool):
		errors.append({"field": "marketing_opt_in", "message": "Marketing opt-in must be true or false."})
	if not isinstance(items, list) or not 1 <= len(items) <= 20:
		errors.append({"field": "items", "message": "Choose between 1 and 20 items."})
	else:
		normalized_items = []
		seen_ids = set()
		for index, item in enumerate(items):
			if not isinstance(item, dict):
				errors.append({"field": f"items[{index}]", "message": "Each item must be an object."})
				continue
			product_id = item.get("id")
			quantity = item.get("quantity")
			if not isinstance(product_id, str) or not 2 <= len(product_id) <= 80:
				errors.append({"field": f"items[{index}].id", "message": "Choose a valid product."})
			elif product_id in seen_ids:
				errors.append({"field": f"items[{index}].id", "message": "Products cannot be duplicated."})
			else:
				seen_ids.add(product_id)
			if isinstance(quantity, bool) or not isinstance(quantity, int) or not 1 <= quantity <= 99:
				errors.append({"field": f"items[{index}].quantity", "message": "Use a quantity from 1 to 99."})
			if isinstance(product_id, str) and isinstance(quantity, int) and not isinstance(quantity, bool):
				normalized_items.append({"id": product_id, "quantity": quantity})

	if errors:
		return None, errors
	return {
		"name": name.strip(),
		"phone": normalized_phone,
		"delivery_area": delivery_area.strip(),
		"card_message": card_message.strip() or None if isinstance(card_message, str) else None,
		"delivery_address": delivery_address.strip() or None if isinstance(delivery_address, str) else None,
		"items": normalized_items,
		"marketing_opt_in": marketing_opt_in,
	}, None


def validation_error(details):
	message = "Order data failed validation."
	return jsonify(
		error={"code": "validation_error", "message": message, "details": details},
		detail=message,
	), 422


def order_dict(order: OrderRequest, customer: Customer | None, delivery_area: DeliveryArea, items: list[OrderRequestItem]) -> dict:
	return {
		"id": order.id,
		"public_ref": order.public_ref,
		"name": customer.full_name if customer else "Deleted customer",
		"phone": customer.phone if customer else None,
		"delivery_area": delivery_area.name,
		"delivery_fee": order.delivery_fee_kes,
		"subtotal": order.subtotal_kes,
		"same_day": order.same_day,
		"delivery_date": order.delivery_date.isoformat() if order.delivery_date else None,
		"delivery_address": order.delivery_address,
		"card_message": order.card_message,
		"status": order.status,
		"created_at": order.created_at.isoformat(),
		"items": [
			{
				"name": item.product_name,
				"price": item.unit_price_kes,
				"quantity": item.quantity,
			}
			for item in items
		],
	}


@orders_bp.post("")
def submit_order():
	order_data, errors = validate_order(request.get_json(silent=True))
	if errors:
		return validation_error(errors)

	with SessionLocal() as db:
		delivery_area = db.scalar(
			select(DeliveryArea).where(
				DeliveryArea.name == order_data["delivery_area"],
				DeliveryArea.is_active.is_(True),
			)
		)
		if delivery_area is None:
			return validation_error([
				{"field": "delivery_area", "message": "That delivery area is not available."}
			])

		requested_ids = [item["id"] for item in order_data["items"]]
		products = db.scalars(
			select(Product).where(
				Product.slug.in_(requested_ids),
				Product.status == "published",
				Product.deleted_at.is_(None),
				Product.is_sold_out.is_(False),
			)
		).all()
		products_by_slug = {product.slug: product for product in products}
		missing_ids = [product_id for product_id in requested_ids if product_id not in products_by_slug]
		if missing_ids:
			return validation_error([
				{"field": "items", "message": "One or more products are no longer available."}
			])

		customer = db.scalar(select(Customer).where(Customer.phone == order_data["phone"]))
		if customer is None:
			customer = Customer(
				full_name=order_data["name"],
				phone=order_data["phone"],
			)
			db.add(customer)
			db.flush()
		else:
			customer.full_name = order_data["name"]

		now = datetime.now(UTC)
		if order_data["marketing_opt_in"]:
			customer.marketing_opt_in = True
			customer.consent_at = now
			customer.unsubscribed_at = None
			customer.consent_source = "cart_checkout"
		else:
			customer.marketing_opt_in = False

		subtotal = sum(
			products_by_slug[item["id"]].base_price_kes * item["quantity"]
			for item in order_data["items"]
		)
		order = OrderRequest(
			customer_id=customer.id,
			delivery_area_id=delivery_area.id,
			delivery_fee_kes=delivery_area.fee_kes,
			subtotal_kes=subtotal,
			same_day=False,
			card_message=order_data["card_message"],
			delivery_address=order_data["delivery_address"],
			status="new",
		)
		db.add(order)
		db.flush()
		public_ref = order.public_ref
		items = []
		for item in order_data["items"]:
			product = products_by_slug[item["id"]]
			order_item = OrderRequestItem(
				order_request_id=order.id,
				product_id=product.id,
				product_name=product.name,
				unit_price_kes=product.base_price_kes,
				quantity=item["quantity"],
			)
			db.add(order_item)
			items.append(order_item)
		db.commit()

		with SessionLocal() as alert_db:
			enqueue_notification(
				alert_db,
				channel="whatsapp",
				recipient=order_data["phone"],
				body=f"Order {public_ref} received. We will confirm delivery and payment on WhatsApp.",
				order_request_id=order.id,
			)
			alert_db.commit()
		return jsonify({
			"id": order.id,
			"public_ref": order.public_ref,
			"status": order.status,
			"subtotal": order.subtotal_kes,
			"delivery_fee": order.delivery_fee_kes,
		}), 201


@orders_bp.get("/admin")
@require_admin
def admin_orders():
	with SessionLocal() as db:
		rows = db.execute(
			select(OrderRequest, Customer, DeliveryArea)
			.outerjoin(Customer, Customer.id == OrderRequest.customer_id)
			.join(DeliveryArea, DeliveryArea.id == OrderRequest.delivery_area_id)
			.order_by(OrderRequest.created_at.desc(), OrderRequest.id.desc())
		).all()
		result = []
		for order, customer, delivery_area in rows:
			items = db.scalars(
				select(OrderRequestItem).where(OrderRequestItem.order_request_id == order.id)
			).all()
			result.append(order_dict(order, customer, delivery_area, items))
		return jsonify(result)


@orders_bp.patch("/<int:order_id>")
@require_admin
def update_order_status(order_id: int):
	body = request.get_json(silent=True)
	status = body.get("status") if isinstance(body, dict) else None
	if status not in {"new", "confirmed", "delivered", "cancelled"}:
		return validation_error([
			{"field": "status", "message": "Choose new, confirmed, delivered or cancelled."}
		])

	with SessionLocal() as db:
		order = db.get(OrderRequest, order_id)
		if order is None:
			return jsonify(detail="Order not found."), 404
		order.status = status
		db.commit()
		customer = db.get(Customer, order.customer_id) if order.customer_id else None
		delivery_area = db.get(DeliveryArea, order.delivery_area_id)
		items = db.scalars(
			select(OrderRequestItem).where(OrderRequestItem.order_request_id == order.id)
		).all()

		if customer and customer.phone:
			with SessionLocal() as alert_db:
				enqueue_notification(
					alert_db,
					channel="whatsapp",
					recipient=customer.phone,
					body=f"Order {order.public_ref} status is now: {status}.",
					order_request_id=order.id,
				)
				alert_db.commit()
		return jsonify(order_dict(order, customer, delivery_area, items))
