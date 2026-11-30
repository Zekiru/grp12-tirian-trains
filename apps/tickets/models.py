from datetime import datetime, timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Sum
from django.utils import timezone

from apps.route_schedules.models import (
    TripSchedule,
    SSeries,
)

GENDER = [
    (0, "Male"),
    (1, "Female"),
]


class Customer(models.Model):
    customer_firstname = models.CharField(max_length=255)
    customer_lastname = models.CharField(max_length=255)
    middle_initial = models.CharField(max_length=1, blank=True, default="")
    birth_date = models.DateField()
    gender = models.IntegerField(choices=GENDER, default=0)

    def __str__(self):
        mid = f" {self.middle_initial}." if self.middle_initial else ""
        return f"{self.customer_firstname}{mid} {self.customer_lastname}"

    class Meta:
        ordering = ["customer_lastname", "customer_firstname"]
        verbose_name = "customer"
        verbose_name_plural = "customers"
        constraints = [
            models.UniqueConstraint(
                fields=["customer_firstname", "middle_initial",
                        "customer_lastname", "birth_date"],
                name="unique_customer_identity",
            )
        ]


class Ticket(models.Model):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="tickets",
    )
    purchase_date = models.DateField(default=timezone.localdate)
    total_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
    )

    def recalculate_total_cost(self):
        total = (
            self.ticket_itineraries.aggregate(
                total=Sum("journey_cost"))["total"]
            or Decimal("0.00")
        )
        Ticket.objects.filter(pk=self.pk).update(total_cost=total)
        self.total_cost = total

    def __str__(self):
        return f"Ticket #{self.pk}"

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(total_cost__gte=0),
                name="total_cost_gte_0",
            )
        ]
        ordering = ["id"]
        verbose_name = "ticket"
        verbose_name_plural = "tickets"


class TicketItinerary(models.Model):
    ticket = models.ForeignKey(
        Ticket,
        on_delete=models.CASCADE,
        related_name="ticket_itineraries",
    )
    trip_order = models.PositiveIntegerField(default=1)
    journey_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
    )
    total_travel_duration = models.DurationField(default=timedelta())

    @property
    def ordered_segments(self):
        if not self.pk:
            return ItinerarySegment.objects.none()
        return self.segments.select_related(
            "schedule__route",
            "schedule__train",
            "schedule__origin_station__s_series",
            "schedule__destination_station__s_series",
        ).order_by("segment_order")

    @property
    def origin_station(self):
        first = self.ordered_segments.first()
        return first.schedule.origin_station if first else None

    @property
    def destination_station(self):
        last = self.ordered_segments.last()
        return last.schedule.destination_station if last else None

    def recalculate_summary(self):
        segs = list(self.ordered_segments)
        if not segs:
            cost = Decimal("0.00")
            duration = timedelta()
        else:
            first_sched = segs[0].schedule
            last_sched = segs[-1].schedule
            route = first_sched.route

            if route.fixed_cost is not None:
                cost = route.fixed_cost
            else:
                cost = sum((s.schedule.trip_cost for s in segs),
                           Decimal("0.00"))

            start_dt = datetime.combine(
                first_sched.trip_date, first_sched.departure_time)
            end_dt = datetime.combine(
                last_sched.trip_date, last_sched.arrival_time)
            if end_dt < start_dt:
                end_dt += timedelta(days=1)
            duration = end_dt - start_dt

        TicketItinerary.objects.filter(pk=self.pk).update(
            journey_cost=cost,
            total_travel_duration=duration,
        )
        self.journey_cost = cost
        self.total_travel_duration = duration

    def __str__(self):
        if not self.pk:
            return f"{self.ticket} (Leg {self.trip_order})"
        origin = self.origin_station
        dest = self.destination_station
        if origin and dest:
            return f"{self.ticket} (Leg {self.trip_order}: {origin} -> {dest})"
        return f"{self.ticket} (Leg {self.trip_order})"

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["ticket", "trip_order"],
                name="unique_ticket_trip_order",
            ),
            models.CheckConstraint(
                condition=models.Q(trip_order__gte=1),
                name="trip_order_gte_1",
            ),
            models.CheckConstraint(
                condition=models.Q(journey_cost__gte=0),
                name="journey_cost_gte_0",
            ),
        ]
        ordering = ["ticket", "trip_order"]
        verbose_name = "ticket itinerary"
        verbose_name_plural = "ticket itineraries"


class ItinerarySegment(models.Model):
    itinerary = models.ForeignKey(
        TicketItinerary,
        on_delete=models.CASCADE,
        related_name="segments",
    )
    schedule = models.ForeignKey(
        TripSchedule,
        on_delete=models.PROTECT,
        related_name="itinerary_segments",
    )
    segment_order = models.PositiveIntegerField(default=1)

    def clean(self):
        super().clean()
        if not self.itinerary_id or not self.schedule_id:
            return

        siblings = list(
            ItinerarySegment.objects.filter(itinerary_id=self.itinerary_id)
            .exclude(pk=self.pk)
            .select_related(
                "schedule__route",
                "schedule__train",
                "schedule__origin_station__s_series",
                "schedule__destination_station__s_series",
            )
            .order_by("segment_order")
        )
        if not siblings:
            return

        # Every segment grouped into the same itinerary leg must share the same route and train
        for sib in siblings:
            if sib.schedule.route_id != self.schedule.route_id:
                raise ValidationError(
                    f"Grouped segments must belong to the same route "
                    f"(expected '{sib.schedule.route}', got '{self.schedule.route}')."
                )
            if sib.schedule.train_id != self.schedule.train_id:
                raise ValidationError(
                    f"Grouped segments must use the same train "
                    f"(expected {sib.schedule.train_id}, got {self.schedule.train_id})."
                )

        # Validate adjacency against immediate predecessor / successor in segment_order
        prev_seg = next((s for s in reversed(siblings)
                        if s.segment_order < self.segment_order), None)
        next_seg = next(
            (s for s in siblings if s.segment_order > self.segment_order), None)

        if prev_seg is not None:
            self._validate_consecutive_pair(prev_seg.schedule, self.schedule)
        if next_seg is not None:
            self._validate_consecutive_pair(self.schedule, next_seg.schedule)

    @staticmethod
    def _validate_consecutive_pair(first: TripSchedule, second: TripSchedule) -> None:
        # 1. Station continuity: first arrival station == second departure station
        if first.destination_station_id != second.origin_station_id:
            raise ValidationError(
                f"Discontinuous segment transfer: '{first.destination_station}' "
                f"does not match next origin '{second.origin_station}'."
            )

        # 2. If S-Series, also enforce consecutive clockwise circular route_order
        if first.route.route_name == "S-Series":
            s_count = SSeries.objects.count()
            first_orig_order = first.origin_station.s_series.route_order
            first_dest_order = first.destination_station.s_series.route_order
            second_dest_order = second.destination_station.s_series.route_order

            if s_count > 0:
                expected_first_dest = (first_orig_order % s_count) + 1
                expected_second_dest = (first_dest_order % s_count) + 1
                if first_dest_order != expected_first_dest or second_dest_order != expected_second_dest:
                    raise ValidationError(
                        "Grouped S-Series segments must follow consecutive clockwise loop route_order."
                    )

        # 3. Time-adjacency: second segment departs on/after first segment arrives (same day, <= 30 min dwell)
        if first.trip_date != second.trip_date:
            raise ValidationError(
                "Grouped segments must occur on the same trip date.")

        arr_dt = datetime.combine(first.trip_date, first.arrival_time)
        dep_dt = datetime.combine(second.trip_date, second.departure_time)
        gap = dep_dt - arr_dt
        if gap < timedelta(0) or gap > timedelta(minutes=30):
            raise ValidationError(
                f"Grouped segments must be time-adjacent "
                f"(arrival {first.arrival_time} -> departure {second.departure_time})."
            )

    # def save(self, *args, **kwargs):
    #     self.full_clean()
    #     super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.itinerary} - Seg {self.segment_order}: {self.schedule}"

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["itinerary", "schedule"],
                name="unique_itinerary_schedule",
            ),
            models.UniqueConstraint(
                fields=["itinerary", "segment_order"],
                name="unique_itinerary_segment_order",
            ),
            models.CheckConstraint(
                condition=models.Q(segment_order__gte=1),
                name="segment_order_gte_1",
            ),
        ]
        ordering = ["itinerary", "segment_order"]
        verbose_name = "itinerary segment"
        verbose_name_plural = "itinerary segments"
