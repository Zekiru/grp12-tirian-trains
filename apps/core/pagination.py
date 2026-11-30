from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import asdict, dataclass
from typing import Any, Generic, TypeVar
from urllib.parse import urlencode

from django.core.paginator import Page, Paginator
from django.db.models import QuerySet
from django.http import HttpRequest

T = TypeVar("T")

DEFAULT_PAGE_SIZE = 10
MAX_PAGE_SIZE = 100


@dataclass(frozen=True, slots=True)
class PaginationResult(Generic[T]):
    """
    Standardized pagination container usable across service functions,
    Django template views, and JSON APIs.
    """

    items: list[T]
    page_obj: Page
    page: int
    page_size: int
    total_items: int
    total_pages: int
    has_next: bool
    has_previous: bool
    next_page: int | None
    previous_page: int | None
    start_index: int
    end_index: int
    page_range: list[int | str]
    query_string: str

    def to_dict(self, *, include_page_obj: bool = False) -> dict[str, Any]:
        """
        Convert to a plain dictionary (e.g., for template context unpacking
        or JSON serialization when `include_page_obj=False`).
        """
        data = asdict(self)
        if not include_page_obj:
            data.pop("page_obj", None)
            data["page_range"] = list(self.page_range)
        return data


def _clamp_int(
    value: int | str | None,
    *,
    default: int,
    minimum: int,
    maximum: int | None = None,
) -> int:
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


def paginate_items(
    object_list: QuerySet[T] | Sequence[T],
    *,
    page: int | str | None = 1,
    page_size: int | str | None = DEFAULT_PAGE_SIZE,
    default_page_size: int = DEFAULT_PAGE_SIZE,
    max_page_size: int = MAX_PAGE_SIZE,
    request: HttpRequest | None = None,
    page_param: str = "page",
    page_size_param: str = "page_size",
    on_each_side: int = 2,
    on_ends: int = 1,
    orphans: int = 0,
    allow_empty_first_page: bool = True,
) -> PaginationResult[T]:
    """
    Project-wide pagination helper for QuerySets or sequences across all apps
    (`trains`, `route_schedules`, `tickets`, `users`, etc.).

    - If `request` is provided and `page` / `page_size` are not explicitly passed,
      reads them automatically from `request.GET`.
    - Clamps out-of-range page numbers and enforces `max_page_size`.
    - Computes elided page ranges (`1, 2, '…', 8, 9`) and preserved query strings
      so templates can build links like `?page={{ pagination.next_page }}{{ pagination.query_string }}`.
    """
    raw_page = page
    raw_page_size = page_size

    if request is not None:
        if page == 1 and page_param in request.GET:
            raw_page = request.GET.get(page_param)
        if page_size == DEFAULT_PAGE_SIZE and page_size_param in request.GET:
            raw_page_size = request.GET.get(page_size_param)

    safe_page = _clamp_int(raw_page, default=1, minimum=1)
    safe_page_size = _clamp_int(
        raw_page_size,
        default=default_page_size,
        minimum=1,
        maximum=max_page_size,
    )

    paginator = Paginator(
        object_list,
        safe_page_size,
        orphans=orphans,
        allow_empty_first_page=allow_empty_first_page,
    )
    page_obj: Page = paginator.get_page(safe_page)

    elided_pages = list(
        paginator.get_elided_page_range(
            number=page_obj.number,
            on_each_side=on_each_side,
            on_ends=on_ends,
        )
    )

    return PaginationResult(
        items=list(page_obj.object_list),
        page_obj=page_obj,
        page=page_obj.number,
        page_size=safe_page_size,
        total_items=paginator.count,
        total_pages=paginator.num_pages,
        has_next=page_obj.has_next(),
        has_previous=page_obj.has_previous(),
        next_page=page_obj.next_page_number() if page_obj.has_next() else None,
        previous_page=page_obj.previous_page_number() if page_obj.has_previous() else None,
        start_index=page_obj.start_index() if paginator.count > 0 else 0,
        end_index=page_obj.end_index() if paginator.count > 0 else 0,
        page_range=elided_pages,
        query_string=build_preserved_query_string(request, page_param=page_param),
    )


class PaginationMixin:
    """
    Drop-in mixin for Django class-based ListView subclasses across the project.
    """

    paginate_by: int = DEFAULT_PAGE_SIZE
    max_paginate_by: int = MAX_PAGE_SIZE
    page_kwarg: str = "page"
    page_size_kwarg: str = "page_size"

    def get_paginate_by(self, queryset: QuerySet) -> int:
        raw = self.request.GET.get(self.page_size_kwarg)
        return _clamp_int(
            raw,
            default=self.paginate_by,
            minimum=1,
            maximum=self.max_paginate_by,
        )

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        page_obj: Page | None = context.get("page_obj")
        paginator: Paginator | None = context.get("paginator")

        if page_obj is not None and paginator is not None:
            context["pagination"] = PaginationResult(
                items=list(page_obj.object_list),
                page_obj=page_obj,
                page=page_obj.number,
                page_size=paginator.per_page,
                total_items=paginator.count,
                total_pages=paginator.num_pages,
                has_next=page_obj.has_next(),
                has_previous=page_obj.has_previous(),
                next_page=page_obj.next_page_number() if page_obj.has_next() else None,
                previous_page=page_obj.previous_page_number() if page_obj.has_previous() else None,
                start_index=page_obj.start_index() if paginator.count > 0 else 0,
                end_index=page_obj.end_index() if paginator.count > 0 else 0,
                page_range=list(
                    paginator.get_elided_page_range(
                        number=page_obj.number,
                        on_each_side=2,
                        on_ends=1,
                    )
                ),
                query_string=build_preserved_query_string(
                    self.request,
                    page_param=self.page_kwarg,
                ),
            )
        return context
