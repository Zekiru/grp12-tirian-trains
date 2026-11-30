from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import ItinerarySegment, Ticket, TicketItinerary


@receiver([post_save, post_delete], sender=ItinerarySegment)
def sync_itinerary_and_ticket_totals(sender, instance, **kwargs):
    itinerary = TicketItinerary.objects.filter(pk=instance.itinerary_id).first()
    if itinerary:
        itinerary.recalculate_summary()
        if Ticket.objects.filter(pk=itinerary.ticket_id).exists():
            itinerary.ticket.recalculate_total_cost()


@receiver([post_save, post_delete], sender=TicketItinerary)
def sync_ticket_total_on_itinerary_change(sender, instance, **kwargs):
    if Ticket.objects.filter(pk=instance.ticket_id).exists():
        instance.ticket.recalculate_total_cost()
