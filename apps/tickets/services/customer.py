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

from ..models import GENDER, Customer
from .utils import resolve_ordering

VALID_GENDER_CODES = {code for code, _ in GENDER}

CUSTOMER_ALLOWED_ORDERING = {
    "id",
    "-id",
    "customer_firstname",
    "-customer_firstname",
    "customer_lastname",
    "-customer_lastname",
    "middle_initial",
    "-middle_initial",
    "birth_date",
    "-birth_date",
    "gender",
    "-gender",
}

CUSTOMER_UPDATABLE_FIELDS = {
    "customer_lastname", "customer_firstname", "middle_initial", "birth_date", "gender"}


def list_customers(
    *,
    search: str | None = None,
    customer_firstname: str | None = None,
    customer_lastname: str | None = None,
    middle_initial: str | None = None,
    gender: int | str | None = None,
    date_from: date | str | None = None,
    date_to: date | str | None = None,
    ordering: str | None = "customer_lastname",
    page: int | str | None = 1,
    page_size: int | str | None = DEFAULT_PAGE_SIZE,
    request: HttpRequest | None = None,
) -> PaginationResult[Customer]:
    """Search, filter, order, and paginate Customer records."""
    qs: QuerySet[Customer] = Customer.objects.all()

    if search:
        term = search.strip()
        if term:
            qs = qs.filter(
                Q(customer_firstname__icontains=term)
                | Q(customer_lastname__icontains=term)
                | Q(middle_initial__icontains=term)
            )

    if customer_firstname:
        qs = qs.filter(
            customer_firstname__icontains=customer_firstname.strip())

    if customer_lastname:
        qs = qs.filter(customer_lastname__icontains=customer_lastname.strip())

    if middle_initial:
        qs = qs.filter(middle_initial__icontains=middle_initial.strip())

    if gender is not None and gender != "":
        try:
            gen_int = int(gender)
            if gen_int in VALID_GENDER_CODES:
                qs = qs.filter(gender=gen_int)
        except (TypeError, ValueError):
            pass

    if date_from:
        qs = qs.filter(birth_date__gte=date_from)

    if date_to:
        qs = qs.filter(birth_date__lte=date_to)

    order_by = resolve_ordering(
        ordering, CUSTOMER_ALLOWED_ORDERING, "customer_lastname")

    if order_by in {"customer_lastname", "-customer_lastname"}:
        secondary = "customer_firstname" if order_by == "customer_lastname" else "-customer_firstname"
        qs = qs.order_by(order_by, secondary)
    else:
        qs = qs.order_by(order_by)

    return paginate_items(
        qs,
        page=page,
        page_size=page_size,
        request=request,
    )


def get_customer(*, pk: int) -> Customer:
    """Retrieve a single Customer by primary key."""
    return Customer.objects.get(pk=pk)


@transaction.atomic
def create_customer(
    *,
    customer_lastname: str,
    customer_firstname: str,
    middle_initial: str,
    birth_date: date,
    gender: int = 0, 
) -> Customer:
    """Validate and create a new Customer."""
    customer = Customer(
        customer_lastname=customer_lastname.strip(),
        customer_firstname=customer_firstname.strip(),
        middle_initial=middle_initial.strip(),
        birth_date=birth_date,
        gender=gender,

    )
    customer.full_clean()
    customer.save()
    return customer


@transaction.atomic
def update_customer(customer: Customer, **fields: Any) -> Customer:
    """Update allowed fields on a Customer and validate."""
    for field_name, value in fields.items():
        if field_name not in CUSTOMER_UPDATABLE_FIELDS:
            raise ValidationError(
                {field_name: f"Field '{field_name}' cannot be updated on Customer."}
            )
        if isinstance(value, str):
            value = value.strip()
        setattr(customer, field_name, value)

    customer.full_clean()
    customer.save()
    return customer


@transaction.atomic
def delete_customer(customer: Customer) -> None:
    """Delete a Customer."""
    customer.delete()
