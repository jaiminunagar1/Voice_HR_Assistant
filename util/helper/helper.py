

from datetime import datetime


def serialize_row(row) -> dict:
    """Convert a SQLAlchemy Row to dict, serializing datetimes to ISO strings."""
    result = {}
    for key in row._fields:
        value = getattr(row, key)
        if isinstance(value, datetime):
            result[key] = value.isoformat()
        else:
            result[key] = value
    return result