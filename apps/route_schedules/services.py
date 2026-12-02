
from django.db import IntegrityError, transaction

from .models import TripSchedule, TrainStation, Route, RouteStation, SSeries, ASeries, ASeriesLink

from django.http import HttpRequest
from django.db.models import Q
from collections import defaultdict, deque

from apps.core.pagination import (
    DEFAULT_PAGE_SIZE,
    PaginationResult,
    paginate_items,
)

S_SERIES = "S-Series"
A_SERIES = "A-Series"

ROUTE_TRAIN_SERIES = {
    S_SERIES: "S",
    A_SERIES: "A",
}

def train_matches_route(train, route):
    required = ROUTE_TRAIN_SERIES.get(route.pk)
    if required is None:
        return True
    return train.model_series.strip().upper() == required

def get_trip_schedules(
        origin=None, destination=None, search=None,
        date_from=None, date_to=None,
        min_cost=None, max_cost=None, ordering=None,
        page: int | str | None = 1,
        page_size: int | str | None = DEFAULT_PAGE_SIZE,
        request: HttpRequest | None = None,
    ) -> PaginationResult[TripSchedule]:
    trips = TripSchedule.objects.select_related(
        "train",
        "route",
        "origin_station",
        "destination_station",
    )

    if origin:
        trips = trips.filter(origin_station=origin)

    if destination:
        trips = trips.filter(destination_station=destination)

    if search:
        trips = trips.filter(
            Q(train__train_id__icontains=search)
            | Q(route__route_name__icontains=search)
            | Q(origin_station__station_name__icontains=search)
            | Q(destination_station__station_name__icontains=search)
        )
    if date_from:
        trips = trips.filter(trip_date__gte=date_from)

    if date_to:
        trips = trips.filter(trip_date__lte=date_to)

    if min_cost is not None:
        trips = trips.filter(trip_cost__gte=min_cost)

    if max_cost is not None:
        trips = trips.filter(trip_cost__lte=max_cost)

    if ordering:
        trips = trips.order_by(ordering)
    else:
        trips = trips.order_by("trip_date", "departure_time")
    
    return paginate_items (
        trips,
        page=page,
        page_size=page_size,
        request=request,
    )


def get_trip_schedule(schedule_id):
    return TripSchedule.objects.select_related(
        "train",
        "route",
        "origin_station",
        "destination_station",
    ).get(pk=schedule_id)


def create_trip_schedule(form):
    return form.save()


def update_trip_schedule(form):
    return form.save()


def delete_trip_schedule(trip):
    trip.delete()

def get_train_stations():
    return TrainStation.objects.all().order_by("station_name")


def get_train_station(station_id):
    return TrainStation.objects.get(pk=station_id)


def create_train_station(form):
    return form.save()


def update_train_station(form):
    return form.save()


def delete_train_station(station):
    station.delete()

def get_routes():
    return Route.objects.all().order_by("route_name")


def get_route(route_name):
    return Route.objects.get(pk=route_name)


def get_route_stations(route):
    return TrainStation.objects.filter(
        routes__route=route
    ).order_by("station_name")

def create_route(form):
    try:
        with transaction.atomic():
            return form.save()

    except IntegrityError:
        form.add_error(
            None,
            "A route with this name already exists."
        )
        return None


def update_route(form):
    return form.save()


def delete_route(route):
    route.delete()

def get_route_station_assignments(route=None):
    assignments = RouteStation.objects.select_related(
        "route",
        "station",
    ).all().order_by("route__route_name", "station__station_name")

    if route:
        assignments = assignments.filter(route=route)

    return assignments


def add_station_to_route(route, station):
    assignment, created = RouteStation.objects.get_or_create(
        route=route,
        station=station,
    )

    return assignment, created


def remove_station_from_route(route, station):
    RouteStation.objects.filter(
        route=route,
        station=station,
    ).delete()

def get_s_series_stations():
    return SSeries.objects.select_related(
        "s_station"
    ).all().order_by("route_order")


def get_s_series_station(station):
    return SSeries.objects.get(s_station=station)

def get_s_series_path(origin, destination):
    order = list(
        SSeries.objects.order_by("route_order").values_list("s_station_id", flat=True)
    )
    if origin.pk not in order or destination.pk not in order:
        return None

    i = order.index(origin.pk)
    path = [origin.pk]
    while path[-1] != destination.pk:
        i = (i + 1) % len(order)  # wraps from last station back to first
        path.append(order[i])
    return path

def create_s_series_station(form):
    return form.save()


def update_s_series_station(form):
    return form.save()


def delete_s_series_station(s_station):
    SSeries.objects.filter(s_station=s_station).delete()

def get_a_series_stations():
    return ASeries.objects.select_related(
        "a_station"
    ).all().order_by("a_station__station_name")


def get_a_series_station(station):
    return ASeries.objects.get(a_station=station)

def get_a_series_path(origin, destination):
    graph = defaultdict(list)
    links = ASeriesLink.objects.values_list(
        "a_origin_id", "a_destination_id", "bidirectional"
    )
    for a, b, bidirectional in links:
        graph[a].append(b)
        if bidirectional:
            graph[b].append(a)

    queue = deque([[origin.pk]])
    seen = {origin.pk}
    while queue:
        path = queue.popleft()
        if path[-1] == destination.pk:
            return path
        for nxt in graph[path[-1]]:
            if nxt not in seen:
                seen.add(nxt)
                queue.append(path + [nxt])
    return None

def create_a_series_station(form):
    return form.save()


def delete_a_series_station(a_station):
    ASeries.objects.filter(a_station=a_station).delete()

def get_a_series_links(station=None):
    links = ASeriesLink.objects.select_related(
        "a_origin__a_station",
        "a_destination__a_station",
    ).order_by(
        "a_origin__a_station__station_name",
        "a_destination__a_station__station_name",
    )

    if station:
        links = links.filter(
            Q(a_origin__a_station=station) 
            | Q(a_destination__a_station=station)
        )

    return links


def get_a_series_link(link_id):
    return ASeriesLink.objects.select_related(
        "a_origin__a_station",
        "a_destination__a_station",
    ).get(pk=link_id)


def create_a_series_link(form):
    return form.save()


def update_a_series_link(form):
    return form.save()


def delete_a_series_link(link):
    link.delete()


def get_trip_path(route, origin, destination):
    if route.pk == S_SERIES:
        return get_s_series_path(origin, destination)
    if route.pk == A_SERIES:
        return get_a_series_path(origin, destination)

    # Any other route: both stations just need to belong to it.
    on_route = set(
        RouteStation.objects.filter(
            route=route, station__in=[origin, destination]
        ).values_list("station_id", flat=True)
    )
    if on_route == {origin.pk, destination.pk}:
        return [origin.pk, destination.pk]
    return None