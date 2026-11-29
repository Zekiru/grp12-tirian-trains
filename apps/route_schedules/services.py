
from .models import TripSchedule, TrainStation, Route
from django.db import IntegrityError, transaction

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
def get_train_stations():
    return TrainStation.objects.all().order_by("station_name")

def get_train_station(station_id):
    return TrainStation.objects.get(pk=station_id)

def get_routes():
    return Route.objects.all().order_by("route_name")

def get_route(route_name):
    return Route.objects.get(pk=route_name)

def get_route_stations(route):
    return TrainStation.objects.filter(
        routestation__route=route
    ).order_by("station_name")

def create_route(form):
    try:
        with transaction.atomic():
            route = form.save()

        return route

    except IntegrityError:
        form.add_error(
            None,
            "A route with this name already exists."
        )
        return None