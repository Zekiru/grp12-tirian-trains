from django.urls import path
from . import views

app_name = "route_schedules"

urlpatterns = [
    path("", views.trip_schedule_list, name="trip_schedule_list"),
]
