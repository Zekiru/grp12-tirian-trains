from django.shortcuts import render, redirect, get_object_or_404
from .forms import TripSearchForm, RouteForm, TripScheduleForm, TrainStationForm
from .services import get_trip_schedules, get_trip_schedule, get_train_station, get_train_stations, get_route, get_routes, get_route_stations, create_route, create_trip_schedule, update_trip_schedule, create_train_station,  update_train_station, update_route
from .models import TrainStation, Route, TripSchedule


def trip_schedule_list(request):
    form = TripSearchForm(request.GET or None)
    trips = []

    if form.is_valid():
        origin = form.cleaned_data["origin"]
        destination = form.cleaned_data["destination"]
        trips = get_trip_schedules(origin, destination)

    return render(
        request,
        "route_schedules/trip_schedule_list.html",
        {
            "form": form, 
            "trips": trips,
            "stations": get_train_stations(),
            "routes": get_routes(),
        },
    )


def trip_schedule_detail(request, schedule_id):
    trip = get_object_or_404(TripSchedule, pk=schedule_id)

    return render(
        request,
        "route_schedules/trip_schedule_detail.html",
        {"trip": trip},
    )


def create_trip_schedule_view(request):
    if request.method == "POST":
        form = TripScheduleForm(request.POST)

        if form.is_valid():
            create_trip_schedule(form)
            return redirect("route_schedules:trip_schedule_list")
    else:
        form = TripScheduleForm()

    return render(
        request,
        "route_schedules/trip_schedule_form.html",
        {"form": form},
    )


def update_trip_schedule_view(request, schedule_id):
    trip = get_object_or_404(TripSchedule, pk=schedule_id)

    if request.method == "POST":
        form = TripScheduleForm(request.POST, instance=trip)

        if form.is_valid():
            update_trip_schedule(form)
            return redirect("route_schedules:trip_schedule_list")
    else:
        form = TripScheduleForm(instance=trip)

    return render(
        request,
        "route_schedules/trip_schedule_form.html",
        {"form": form, "trip": trip},
    )


def delete_trip_schedule_view(request, schedule_id):
    trip = get_object_or_404(TripSchedule, pk=schedule_id)

    if request.method == "POST":
        trip.delete()
        return redirect("route_schedules:trip_schedule_list")

    return render(
        request,
        "route_schedules/trip_schedule_delete.html",
        {"trip": trip},
    )



def train_station_list(request):
    stations = get_train_stations()

    return render(
        request,
        "route_schedules/train_station_list.html",
        {"stations": stations},
    )


def train_station_detail(request, station_id):
    station = get_object_or_404(TrainStation, pk=station_id)

    return render(
        request,
        "route_schedules/train_station_detail.html",
        {"station": station},
    )


def create_train_station_view(request):
    if request.method == "POST":
        form = TrainStationForm(request.POST)

        if form.is_valid():
            create_train_station(form)
            return redirect("route_schedules:train_station_list")
    else:
        form = TrainStationForm()

    return render(
        request,
        "route_schedules/train_station_form.html",
        {"form": form},
    )


def update_train_station_view(request, station_id):
    station = get_object_or_404(TrainStation, pk=station_id)

    if request.method == "POST":
        form = TrainStationForm(request.POST, instance=station)

        if form.is_valid():
            update_train_station(form)
            return redirect("route_schedules:train_station_list")
    else:
        form = TrainStationForm(instance=station)

    return render(
        request,
        "route_schedules/train_station_form.html",
        {"form": form, "station": station},
    )


def route_list(request):
    routes = get_routes()

    return render(
        request,
        "route_schedules/route_list.html",
        {"routes": routes},
    )


def route_detail(request, route_name):
    route = get_object_or_404(Route, pk=route_name)
    stations = get_route_stations(route)

    return render(
        request,
        "route_schedules/route_detail.html",
        {"route": route, "stations": stations},
    )


def create_route_view(request):
    if request.method == "POST":
        form = RouteForm(request.POST)

        if form.is_valid():
            route = create_route(form)

            if route:
                return redirect("route_schedules:route_list")
    else:
        form = RouteForm()

    return render(
        request,
        "route_schedules/route_form.html",
        {"form": form},
    )


def update_route_view(request, route_name):
    route = get_object_or_404(Route, pk=route_name)

    if request.method == "POST":
        form = RouteForm(request.POST, instance=route)

        if form.is_valid():
            update_route(form)
            return redirect("route_schedules:route_list")
    else:
        form = RouteForm(instance=route)

    return render(
        request,
        "route_schedules/route_form.html",
        {"form": form, "route": route},
    )
