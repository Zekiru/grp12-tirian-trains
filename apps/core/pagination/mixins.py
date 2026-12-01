from __future__ import annotations

from typing import Any

from django.core.paginator import Page, Paginator
from django.db.models import QuerySet

from .constants import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE
from .types import PaginationResult
from .utils import clamp_int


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
        return clamp_int(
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
            context["pagination"] = PaginationResult.from_page(
                page_obj,
                paginator,
                request=self.request,
                page_param=self.page_kwarg,
            )
        return context
