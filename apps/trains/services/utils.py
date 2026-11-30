from __future__ import annotations


def resolve_ordering(
    ordering: str | None,
    allowed_fields: set[str],
    default: str,
) -> str:
    """Return `ordering` if present in `allowed_fields`, otherwise `default`."""
    if ordering and ordering in allowed_fields:
        return ordering
    return default


def parse_bool(value: bool | str | int | None) -> bool | None:
    """Normalize query-string or form boolean values into `True`, `False`, or `None`."""
    if value is None or value == "":
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return bool(value)
    normalized = str(value).strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    return None
