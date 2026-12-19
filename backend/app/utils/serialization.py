import base64
from datetime import date, datetime, time
from decimal import Decimal
from enum import Enum
from uuid import UUID


def serialize_value(value):
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, UUID):
        return str(value)
    if isinstance(value, Enum):
        return serialize_value(value.value)
    if isinstance(value, bytes):
        return base64.b64encode(value).decode("ascii")
    if isinstance(value, dict):
        return {str(key): serialize_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [serialize_value(item) for item in value]

    from sqlalchemy import inspect

    try:
        inspected = inspect(value)
    except Exception:
        return str(value)

    if hasattr(inspected, "mapper"):
        return serialize_model(value)
    return str(value)


def serialize_model(model, excludes=None):
    if model is None:
        return None

    excluded = set(excludes or ())
    from sqlalchemy import inspect

    inspected = inspect(model)
    result = {}
    for column in inspected.mapper.column_attrs:
        key = column.key
        if key not in excluded:
            result[key] = serialize_value(getattr(model, key, None))
    return result


def to_dict(model, excludes=None):
    return serialize_model(model, excludes=excludes)
