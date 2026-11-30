from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Generic, TypeVar

from django.core.paginator import Page, Paginator
from django.http import HttpRequest

from .utils import build_preserved_query_string

T = TypeVar("T")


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

    @classmethod
    def from_page(
        cls,
        page_obj: Page,
        paginator: Paginator,
        *,
        request: HttpRequest | None = None,
        page_param: str = "page",
        on_each_side: int = 2,
        on_ends: int = 1,
    ) -> PaginationResult[T]:
        """Build a standardized `PaginationResult` from a Django `Page` and `Paginator`."""
        elided_pages = list(
            paginator.get_elided_page_range(
                number=page_obj.number,
                on_each_side=on_each_side,
                on_ends=on_ends,
            )
        )
        return cls(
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
            page_range=elided_pages,
            query_string=build_preserved_query_string(request, page_param=page_param),
        )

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
