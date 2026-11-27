
from .models import TripSchedule


def get_trip_schedules(origin=None, destination=None):
    trips = TripSchedule.objects.select_related(
        "train",
        "route",
        "origin_station",
        "destination_station",
    ).all().order_by("trip_date", "departure_time")

    if origin:
        trips = trips.filter(origin_station=origin)

    if destination:
        trips = trips.filter(destination_station=destination)

    return trips
