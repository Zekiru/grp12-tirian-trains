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

from ..models import Train
from .utils import parse_bool, resolve_ordering

TRAIN_ALLOWED_ORDERING = {
    "id",
    "-id",
    "train_id",
    "-train_id",
    "model_series",
    "-model_series",
    "model_number",
    "-model_number",
    "max_speed",
    "-max_speed",
    "seat_count",
    "-seat_count",
    "toilet_count",
    "-toilet_count",
}

TRAIN_UPDATABLE_FIELDS = {
    "train_id",
    "model_series",
    "model_number",
    "max_speed",
    "seat_count",
    "toilet_count",
    "reclining_seats",
    "folding_tables",
    "disability_access",
    "luggage_storage",
    "vending_machines",
    "food_service",
}


def list_trains(
    *,
    search: str | None = None,
    model_series: str | None = None,
    model_number: str | None = None,
    min_speed: int | None = None,
    max_speed: int | None = None,
    min_seats: int | None = None,
    reclining_seats: bool | str | None = None,
    folding_tables: bool | str | None = None,
    disability_access: bool | str | None = None,
    luggage_storage: bool | str | None = None,
    vending_machines: bool | str | None = None,
    food_service: bool | str | None = None,
    ordering: str | None = "train_id",
    page: int | str | None = 1,
    page_size: int | str | None = DEFAULT_PAGE_SIZE,
    request: HttpRequest | None = None,
) -> PaginationResult[Train]:
    """Search, filter, order, and paginate Train records."""
    qs: QuerySet[Train] = Train.objects.all()

    if search:
        term = search.strip()
        if term:
            qs = qs.filter(
                Q(train_id__icontains=term)
                | Q(model_series__icontains=term)
                | Q(model_number__icontains=term)
            )

    if model_series:
        qs = qs.filter(model_series__iexact=model_series.strip())

    if model_number:
        qs = qs.filter(model_number__iexact=model_number.strip())

    if min_speed is not None:
        qs = qs.filter(max_speed__gte=min_speed)

    if max_speed is not None:
        qs = qs.filter(max_speed__lte=max_speed)

    if min_seats is not None:
        qs = qs.filter(seat_count__gte=min_seats)

    amenity_filters = {
        "reclining_seats": parse_bool(reclining_seats),
        "folding_tables": parse_bool(folding_tables),
        "disability_access": parse_bool(disability_access),
        "luggage_storage": parse_bool(luggage_storage),
        "vending_machines": parse_bool(vending_machines),
        "food_service": parse_bool(food_service),
    }
    for field_name, bool_val in amenity_filters.items():
        if bool_val is not None:
            qs = qs.filter(**{field_name: bool_val})

    order_by = resolve_ordering(ordering, TRAIN_ALLOWED_ORDERING, "train_id")
    qs = qs.order_by(order_by)

    return paginate_items(
        qs,
        page=page,
        page_size=page_size,
        request=request,
    )


def get_train(*, pk: int | None = None, train_id: str | None = None) -> Train:
    """Retrieve a single Train by primary key or unique `train_id`."""
    if pk is not None:
        return Train.objects.get(pk=pk)
    if train_id is not None:
        return Train.objects.get(train_id=train_id.strip())
    raise ValueError("Either 'pk' or 'train_id' must be provided.")


@transaction.atomic
def create_train(
    *,
    train_id: str,
    model_series: str,
    model_number: str,
    max_speed: int,
    seat_count: int,
    toilet_count: int,
    reclining_seats: bool = False,
    folding_tables: bool = False,
    disability_access: bool = False,
    luggage_storage: bool = False,
    vending_machines: bool = False,
    food_service: bool = False,
) -> Train:
    """Validate and create a new Train instance."""
    train = Train(
        train_id=train_id.strip(),
        model_series=model_series.strip(),
        model_number=model_number.strip(),
        max_speed=max_speed,
        seat_count=seat_count,
        toilet_count=toilet_count,
        reclining_seats=bool(reclining_seats),
        folding_tables=bool(folding_tables),
        disability_access=bool(disability_access),
        luggage_storage=bool(luggage_storage),
        vending_machines=bool(vending_machines),
        food_service=bool(food_service),
    )
    train.full_clean()
    train.save()
    return train


@transaction.atomic
def update_train(train: Train, **fields: Any) -> Train:
    """Update allowed fields on an existing Train instance and run model validation."""
    for field_name, value in fields.items():
        if field_name not in TRAIN_UPDATABLE_FIELDS:
            raise ValidationError({field_name: f"Field '{field_name}' cannot be updated on Train."})
        if isinstance(value, str) and field_name in {"train_id", "model_series", "model_number"}:
            value = value.strip()
        setattr(train, field_name, value)

    train.full_clean()
    train.save()
    return train


@transaction.atomic
def delete_train(train: Train) -> None:
    """Delete a Train instance."""
    train.delete()
