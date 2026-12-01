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

from ..models import Customer, Ticket
from .utils import resolve_ordering

TICKET_ALLOWED_ORDERING = {
    "id",
    "-id",
    "purchase_date",
    "-purchase_date",
    "total_cost",
    "-total_cost",
}

TICKET_UPDATABLE_FIELDS = {
    "customer", "purchase_date"}


def list_tickets(
    *,
    search: str | None = None,
    customer: str | None = None,
    date_from: date | str | None = None,
    date_to: date | str | None = None,
    ordering: str | None = "id",
    page: int | str | None = 1,
    page_size: int | str | None = DEFAULT_PAGE_SIZE,
    request: HttpRequest | None = None,
) -> PaginationResult[Ticket]:
    """Search, filter, order, and paginate Ticket records."""
    qs: QuerySet[Ticket] = Ticket.objects.all()

    if search:
        term = search.strip()
        if term:
            query = (
                Q(customer__customer_firstname__icontains=term) 
                |Q(customer__customer_lastname__icontains=term)
            )

            if term.isdigit():
                query |= Q(pk=int(term))

            qs = qs.filter(query)

    if customer is not None and customer != "":
        try:
            qs = qs.filter(customer_id=int(customer))
        except (TypeError, ValueError):
            pass

    if date_from:
        qs = qs.filter(purchase_date__gte=date_from)

    if date_to:
        qs = qs.filter(purchase_date__lte=date_to)

    order_by = resolve_ordering(
        ordering, TICKET_ALLOWED_ORDERING, "id")
    qs = qs.order_by(order_by, "pk")

    return paginate_items(
        qs,
        page=page,
        page_size=page_size,
        request=request,
    )


def get_ticket(*, pk: int) -> Ticket:
    """Retrieve a single Ticket by primary key."""
    return Ticket.objects.select_related("customer").get(pk=pk)

@transaction.atomic
def create_ticket(
    *,
    customer: Customer,
    purchase_date: date,
) -> Ticket:
    """Validate and create a new Ticket."""
    ticket = Ticket(
        customer=customer,
        purchase_date=purchase_date,
    )
    ticket.full_clean()
    ticket.save()
    return ticket


@transaction.atomic
def update_ticket(ticket: Ticket, **fields: Any) -> Ticket:
    """Update allowed fields on a Ticket and validate."""
    for field_name, value in fields.items():
        if field_name not in TICKET_UPDATABLE_FIELDS:
            raise ValidationError(
                {field_name: f"Field '{field_name}' cannot be updated on Ticket."}
            )
        if isinstance(value, str):
            value = value.strip()
        setattr(ticket, field_name, value)

    ticket.full_clean()
    ticket.save()
    return ticket


@transaction.atomic
def delete_ticket(ticket: Ticket) -> None:
    """Delete a Ticket."""
    ticket.delete()
