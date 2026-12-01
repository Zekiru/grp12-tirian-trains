from django.contrib import admin
from .models import Customer, ItinerarySegment, Ticket, TicketItinerary


class ItinerarySegmentInline(admin.TabularInline):
    model = ItinerarySegment
    extra = 0
    fields = ("segment_order", "schedule")
    ordering = ("segment_order",)
    autocomplete_fields = ("schedule",)
    show_change_link = True


class TicketItineraryInline(admin.TabularInline):
    model = TicketItinerary
    extra = 0
    fields = ("trip_order", "journey_cost", "total_travel_duration")
    readonly_fields = ("journey_cost", "total_travel_duration")
    ordering = ("trip_order",)
    show_change_link = True


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("__str__", "birth_date", "gender")
    list_filter = ("gender",)
    search_fields = ("customer_lastname", "customer_firstname")


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("__str__", "customer", "purchase_date", "total_cost")
    list_filter = ("purchase_date",)
    search_fields = ("id", "customer__customer_lastname", "customer__customer_firstname")
    autocomplete_fields = ("customer",)
    readonly_fields = ("total_cost",)
    inlines = [TicketItineraryInline]


@admin.register(TicketItinerary)
class TicketItineraryAdmin(admin.ModelAdmin):
    list_display = ("__str__", "ticket", "trip_order", "journey_cost", "total_travel_duration")
    list_filter = ("trip_order",)
    list_select_related = ("ticket",)
    ordering = ("ticket", "trip_order")
    autocomplete_fields = ("ticket",)
    readonly_fields = ("journey_cost", "total_travel_duration")
    search_fields = (
        "ticket__id",
        "segments__schedule__origin_station__station_name",
        "segments__schedule__destination_station__station_name",
    )
    inlines = [ItinerarySegmentInline]


@admin.register(ItinerarySegment)
class ItinerarySegmentAdmin(admin.ModelAdmin):
    list_display = ("__str__", "itinerary", "segment_order", "schedule")
    list_filter = ("segment_order",)
    list_select_related = ("itinerary", "schedule")
    ordering = ("itinerary", "segment_order")
    autocomplete_fields = ("itinerary", "schedule")
    search_fields = (
        "itinerary__ticket__id",
        "schedule__origin_station__station_name",
        "schedule__destination_station__station_name",
    )
