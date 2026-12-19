import re


def normalize_kenyan_phone(value: str) -> str | None:
	digits = re.sub(r"\D", "", value)
	if digits.startswith("00"):
		digits = digits[2:]
	if digits.startswith("254") and len(digits) == 12:
		return digits
	if digits.startswith("0") and len(digits) == 10:
		return f"254{digits[1:]}"
	if len(digits) == 9:
		return f"254{digits}"
	return None
