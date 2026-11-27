
from django.shortcuts import render

from .forms import TripSearchForm
from .services import get_trip_schedules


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
