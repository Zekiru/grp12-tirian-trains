from django.shortcuts import render
from .forms import TripSearchForm, RouteForm
from .services import get_trip_schedules, get_train_station, get_train_stations, get_route, get_routes, get_route_stations, create_route
from .models import TrainStation, Route

def trip_schedule_list(request):
    form = TripSearchForm(request.GET or None)

    trips = []

    if form.is_valid():
        origin = form.cleaned_data["origin"]
        destination = form.cleaned_data["destination"]

        trips = get_trip_schedules(origin, destination)

    context = {
        "form": form,
        "trips": trips,
    }

    return render(
        request,
        "route_schedules/trip_schedule_list.html",
        context,
    )

def train_station_detail(request, station_id):
    try:
        station = get_train_station(station_id)
    except TrainStation.DoesNotExist:
        return render(
            request,
            "route_schedules/train_station_detail.html",
            {"station": None},
            status=404,
        )

    return render(
        request,
        "route_schedules/train_station_detail.html",
        {"station": station},
    )

def train_station_list(request):
    stations = get_train_stations()

    context = {
        "stations": stations,
    }

    return render(
        request,
        "route_schedules/train_station_list.html",
        context,
    )

def route_list(request):
    routes = get_routes()

    context = {
        "routes": routes,
    }

    return render(
        request,
        "route_schedules/route_list.html",
        context,
    )

def route_detail(request, route_name):
    try:
        route = get_route(route_name)
    except Route.DoesNotExist:
        return render(
            request,
            "route_schedules/route_detail.html",
            {"route": None},
            status=404,
        )

    stations = get_route_stations(route)

    context = {
        "route": route,
        "stations": stations,
    }

    return render(
        request,
        "route_schedules/route_detail.html",
        context,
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