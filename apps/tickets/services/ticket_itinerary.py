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

from ..models import TicketItinerary, Ticket, Customer, ItinerarySegment
from .utils import resolve_ordering

ITINERARY_ALLOWED_ORDERING = {
    "ticket__ticket_pk",
    "-ticket__ticket_pk",
    "journey_cost",
    "-journey_cost",
    "total_travel_duration",
    "-total_travel_duration",
}


def list_itineraries(
    *,
    search: str | None = None,
    ticket_pk: int | None = None,
    cost_from: int | None = None,
    cost_to: int | None = None,
    duration_from: int | None = None,
    duration_to: int | None = None,
    ordering: str | None = "-ticket_pk",
    page: int | str | None = 1,
    page_size: int | str | None = DEFAULT_PAGE_SIZE,
    request: HttpRequest | None = None,
) -> PaginationResult[TicketItinerary]:
    """Search, filter, order, and paginate Itinerary records."""
    qs: QuerySet[TicketItinerary] = TicketItinerary.objects.select_related(
        "ticket").all()

    if search:
        term = search.strip()
        if term:
            qs = qs.filter(
                Q(origin_station__icontains=term)
                | Q(destination_station__icontains=term)
                | Q(ticket__ticket_pk__icontains=term)
                | Q(ticket__customer__customer_firstname__icontains=term)
                | Q(ticket__customer__customer_lastname__icontains=term)
                | Q(ticket__customer__middle_initial__icontains=term)
                | Q(ticket__customer__middle_initial__icontains=term)
            )

    if ticket_pk:
        qs = qs.filter(ticket__id__iexact=ticket_pk.strip())

    if ticket_pk is not None:
        qs = qs.filter(ticket__id=ticket_pk)

    if cost_from:
        qs = qs.filter(journey_cost__gte=cost_from)

    if cost_to:
        qs = qs.filter(journey_cost__lte=cost_to)

    if duration_from:
        qs = qs.filter(total_travel_duration__gte=duration_from)

    if duration_to:
        qs = qs.filter(total_travel_duration__lte=duration_to)

    order_by = resolve_ordering(
        ordering, ITINERARY_ALLOWED_ORDERING, "-ticket__ticket_pk")
    qs = qs.order_by(order_by, "-id")

    return paginate_items(
        qs,
        page=page,
        page_size=page_size,
        request=request,
    )


def list_schedules(
    *,
    ticket_itinerary_pk: int | None = None,
    ordering: str | None = "segment_order",
    page: int | str | None = 1,
    page_size: int | str | None = DEFAULT_PAGE_SIZE,
    request: HttpRequest | None = None,
) -> PaginationResult[TicketItinerary]:
    """Search, filter, order, and paginate Schedule records."""
    qs: QuerySet[ItinerarySegment] = ItinerarySegment.objects.select_related(
        "ticket_itinerary").all()

    if ticket_itinerary_pk:
        qs = qs.filter(ticket_itinerary_pk__iexact=ticket_itinerary_pk.strip())

    if ticket_itinerary_pk is not None:
        qs = qs.filter(tticket_itinerary_pk=ticket_itinerary_pk)

    order_by = resolve_ordering(
        ordering, ITINERARY_ALLOWED_ORDERING, "segment_order")
    qs = qs.order_by(order_by, "-id")

    return paginate_items(
        qs,
        page=page,
        page_size=page_size,
        request=request,
    )


def get_itinerary(*, pk: int) -> TicketItinerary:
    """Retrieve a single Itinerary with related ticket and customer preloaded."""
    return TicketItinerary.objects.select_related("ticket", "customer").get(pk=pk)


@transaction.atomic
def create_itinerary(
    *,
    ticket: Ticket | int,
    customer: Customer | int,
) -> TicketItinerary:
    """Validate and create a new Itinerary entry."""
    ticket_obj = ticket if isinstance(
        ticket, Ticket) else Ticket.objects.get(pk=ticket)
    customer_obj = customer if isinstance(
        customer, Customer) else Customer.objects.get(pk=customer)

    itinerary = TicketItinerary(
        ticket=ticket_obj,
        customer=customer_obj,
    )
    itinerary.full_clean()
    itinerary.save()
    return itinerary


@transaction.atomic
def delete_itinerary(itinerary: TicketItinerary) -> None:
    """Delete an Itinerary."""
    itinerary.delete()
