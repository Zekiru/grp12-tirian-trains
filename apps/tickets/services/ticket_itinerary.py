from __future__ import annotations

from django.db import transaction
from django.db.models import Max
from ..models import Ticket, TicketItinerary


def get_itinerary(*, pk: int) -> TicketItinerary:
    """Retrieve a single Itinerary with related ticket and customer preloaded."""
    return TicketItinerary.objects.select_related(
        "ticket", "ticket__customer"
    ).get(pk=pk)


@transaction.atomic
def create_itinerary(
    *,
    ticket: Ticket | int,
    trip_order: int | None = None,
) -> TicketItinerary:
    """Validate and create a new Itinerary leg and recalculate totals."""
    ticket_obj = (
        ticket if isinstance(ticket, Ticket) else Ticket.objects.get(pk=ticket)
    )

    if trip_order is None:
        max_order = (
            ticket_obj.ticket_itineraries.aggregate(max_order=Max("trip_order"))[
                "max_order"
            ]
            or 0
        )
        trip_order = max_order + 1

    itinerary = TicketItinerary(
        ticket=ticket_obj,
        trip_order=trip_order,
    )
    itinerary.full_clean()
    itinerary.save()
    itinerary.recalculate_summary()
    ticket_obj.recalculate_total_cost()
    return itinerary


@transaction.atomic
def delete_itinerary(itinerary: TicketItinerary) -> None:
    """Delete an Itinerary leg and recalculate the parent ticket's total cost."""
    ticket_obj = itinerary.ticket
    itinerary.delete()
    ticket_obj.recalculate_total_cost()