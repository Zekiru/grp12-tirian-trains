from __future__ import annotations

from typing import Any

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q, QuerySet
from django.http import HttpRequest

from apps.core.pagination import (
    DEFAULT_PAGE_SIZE,
    PaginationResult,
    paginate_items,
)

from ..models import MaintenanceCrew
from .utils import resolve_ordering

CREW_ALLOWED_ORDERING = {
    "id",
    "-id",
    "crew_firstname",
    "-crew_firstname",
    "crew_lastname",
    "-crew_lastname",
}

CREW_UPDATABLE_FIELDS = {"crew_firstname", "crew_lastname"}


def list_maintenance_crew(
    *,
    search: str | None = None,
    crew_firstname: str | None = None,
    crew_lastname: str | None = None,
    ordering: str | None = "crew_lastname",
    page: int | str | None = 1,
    page_size: int | str | None = DEFAULT_PAGE_SIZE,
    request: HttpRequest | None = None,
) -> PaginationResult[MaintenanceCrew]:
    """Search, filter, order, and paginate MaintenanceCrew records."""
    qs: QuerySet[MaintenanceCrew] = MaintenanceCrew.objects.all()

    if search:
        term = search.strip()
        if term:
            qs = qs.filter(
                Q(crew_firstname__icontains=term) | Q(crew_lastname__icontains=term)
            )

    if crew_firstname:
        qs = qs.filter(crew_firstname__icontains=crew_firstname.strip())

    if crew_lastname:
        qs = qs.filter(crew_lastname__icontains=crew_lastname.strip())

    order_by = resolve_ordering(ordering, CREW_ALLOWED_ORDERING, "crew_lastname")
    if order_by in {"crew_lastname", "-crew_lastname"}:
        secondary = "crew_firstname" if order_by == "crew_lastname" else "-crew_firstname"
        qs = qs.order_by(order_by, secondary)
    else:
        qs = qs.order_by(order_by)

    return paginate_items(
        qs,
        page=page,
        page_size=page_size,
        request=request,
    )


def get_maintenance_crew(*, pk: int) -> MaintenanceCrew:
    """Retrieve a single MaintenanceCrew member by primary key."""
    return MaintenanceCrew.objects.get(pk=pk)


@transaction.atomic
def create_maintenance_crew(
    *,
    crew_firstname: str,
    crew_lastname: str,
) -> MaintenanceCrew:
    """Validate and create a new MaintenanceCrew member."""
    crew = MaintenanceCrew(
        crew_firstname=crew_firstname.strip(),
        crew_lastname=crew_lastname.strip(),
    )
    crew.full_clean()
    crew.save()
    return crew


@transaction.atomic
def update_maintenance_crew(crew: MaintenanceCrew, **fields: Any) -> MaintenanceCrew:
    """Update allowed fields on a MaintenanceCrew member and validate."""
    for field_name, value in fields.items():
        if field_name not in CREW_UPDATABLE_FIELDS:
            raise ValidationError(
                {field_name: f"Field '{field_name}' cannot be updated on MaintenanceCrew."}
            )
        if isinstance(value, str):
            value = value.strip()
        setattr(crew, field_name, value)

    crew.full_clean()
    crew.save()
    return crew


@transaction.atomic
def delete_maintenance_crew(crew: MaintenanceCrew) -> None:
    """Delete a MaintenanceCrew member."""
    crew.delete()
