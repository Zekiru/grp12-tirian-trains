from __future__ import annotations

from collections.abc import Iterable
from urllib.parse import urlencode

from django.http import HttpRequest


def clamp_int(
    value: int | str | None,
    *,
    default: int,
    minimum: int,
    maximum: int | None = None,
) -> int:
    """Parse an integer within `[minimum, maximum]`, falling back to `default`."""
    try:
        parsed = int(value) if value not in (None, "") else default
    except (TypeError, ValueError):
        parsed = default

    if parsed < minimum:
        parsed = minimum
    if maximum is not None and parsed > maximum:
        parsed = maximum
    return parsed


def build_preserved_query_string(
    request: HttpRequest | None,
    *,
    page_param: str = "page",
    extra_exclude: Iterable[str] = (),
) -> str:
    """
    Preserve active filter/search/ordering GET parameters across pagination links
    (e.g. `?search=451&ordering=-max_speed` -> `&search=451&ordering=-max_speed`).
    """
    if request is None:
        return ""

    excluded = {page_param, *extra_exclude}
    params = [
        (key, val)
        for key in request.GET
        if key not in excluded
        for val in request.GET.getlist(key)
        if val != ""
    ]
    if not params:
        return ""
    return f"&{urlencode(params)}"
