from __future__ import annotations

from datetime import date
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

from ..models import CONDITION, Maintenance, MaintenanceCrew, Train
from .utils import resolve_ordering

VALID_CONDITION_CODES = {code for code, _ in CONDITION}

MAINTENANCE_ALLOWED_ORDERING = {
    "id",
    "-id",
    "maintenance_date",
    "-maintenance_date",
    "condition",
    "-condition",
    "task",
    "-task",
    "train__train_id",
    "-train__train_id",
    "crew__crew_lastname",
    "-crew__crew_lastname",
}

MAINTENANCE_UPDATABLE_FIELDS = {
    "train",
    "train_id",
    "crew",
    "crew_id",
    "condition",
    "maintenance_date",
    "task",
    "description",
}


def list_maintenance_logs(
    *,
    search: str | None = None,
    train_id: str | None = None,
    train_pk: int | None = None,
    crew_pk: int | None = None,
    condition: int | str | None = None,
    date_from: date | str | None = None,
    date_to: date | str | None = None,
    ordering: str | None = "-maintenance_date",
    page: int | str | None = 1,
    page_size: int | str | None = DEFAULT_PAGE_SIZE,
    request: HttpRequest | None = None,
) -> PaginationResult[Maintenance]:
    """Search, filter, order, and paginate Maintenance log records."""
    qs: QuerySet[Maintenance] = Maintenance.objects.select_related("train", "crew").all()

    if search:
        term = search.strip()
        if term:
            qs = qs.filter(
                Q(task__icontains=term)
                | Q(description__icontains=term)
                | Q(train__train_id__icontains=term)
                | Q(train__model_series__icontains=term)
                | Q(train__model_number__icontains=term)
                | Q(crew__crew_firstname__icontains=term)
                | Q(crew__crew_lastname__icontains=term)
            )

    if train_id:
        qs = qs.filter(train__train_id__iexact=train_id.strip())

    if train_pk is not None:
        qs = qs.filter(train_id=train_pk)

    if crew_pk is not None:
        qs = qs.filter(crew_id=crew_pk)

    if condition is not None and condition != "":
        try:
            cond_int = int(condition)
            if cond_int in VALID_CONDITION_CODES:
                qs = qs.filter(condition=cond_int)
        except (TypeError, ValueError):
            pass

    if date_from:
        qs = qs.filter(maintenance_date__gte=date_from)

    if date_to:
        qs = qs.filter(maintenance_date__lte=date_to)

    order_by = resolve_ordering(ordering, MAINTENANCE_ALLOWED_ORDERING, "-maintenance_date")
    qs = qs.order_by(order_by, "-id")

    return paginate_items(
        qs,
        page=page,
        page_size=page_size,
        request=request,
    )


def get_maintenance_log(*, pk: int) -> Maintenance:
    """Retrieve a single Maintenance log with related train and crew preloaded."""
    return Maintenance.objects.select_related("train", "crew").get(pk=pk)


@transaction.atomic
def create_maintenance_log(
    *,
    train: Train | int,
    crew: MaintenanceCrew | int,
    maintenance_date: date | str,
    task: str,
    condition: int = 0,
    description: str = "",
) -> Maintenance:
    """Validate and create a new Maintenance log entry."""
    train_obj = train if isinstance(train, Train) else Train.objects.get(pk=train)
    crew_obj = crew if isinstance(crew, MaintenanceCrew) else MaintenanceCrew.objects.get(pk=crew)

    log = Maintenance(
        train=train_obj,
        crew=crew_obj,
        condition=condition,
        maintenance_date=maintenance_date,
        task=task.strip(),
        description=(description or "").strip(),
    )
    log.full_clean()
    log.save()
    return log


@transaction.atomic
def update_maintenance_log(log: Maintenance, **fields: Any) -> Maintenance:
    """Update allowed fields on an existing Maintenance log entry and validate."""
    for field_name, value in fields.items():
        if field_name not in MAINTENANCE_UPDATABLE_FIELDS:
            raise ValidationError(
                {field_name: f"Field '{field_name}' cannot be updated on Maintenance."}
            )
        if field_name in {"task", "description"} and isinstance(value, str):
            value = value.strip()
        setattr(log, field_name, value)

    log.full_clean()
    log.save()
    return log


@transaction.atomic
def delete_maintenance_log(log: Maintenance) -> None:
    """Delete a Maintenance log entry."""
    log.delete()
