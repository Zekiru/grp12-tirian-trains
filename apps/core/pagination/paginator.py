from __future__ import annotations

from collections.abc import Sequence
from typing import TypeVar

from django.core.paginator import Page, Paginator
from django.db.models import QuerySet
from django.http import HttpRequest

from .constants import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE
from .types import PaginationResult
from .utils import clamp_int

T = TypeVar("T")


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
    Project-wide pagination helper for QuerySets or sequences across all apps.
    """
    raw_page = page
    raw_page_size = page_size

    if request is not None:
        if page == 1 and page_param in request.GET:
            raw_page = request.GET.get(page_param)
        if page_size == DEFAULT_PAGE_SIZE and page_size_param in request.GET:
            raw_page_size = request.GET.get(page_size_param)

    safe_page = clamp_int(raw_page, default=1, minimum=1)
    safe_page_size = clamp_int(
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

    return PaginationResult.from_page(
        page_obj,
        paginator,
        request=request,
        page_param=page_param,
        on_each_side=on_each_side,
        on_ends=on_ends,
    )
