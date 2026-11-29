from django.urls import path
from . import views

app_name = "route_schedules"

urlpatterns = [
    path("", views.trip_schedule_list, name="trip_schedule_list"),

    path("stations/", views.train_station_list, name="train_station_list"),

    path("stations/<str:station_id>/",views.train_station_detail, name="train_station_detail"),

    path("routes/", views.route_list, name="route_list"),path("routes/", views.route_list, name="route_list"),

    path("routes/<str:route_name>/",views.route_detail,name="route_detail"),

    path("routes/create/", views.create_route_view, name="create_route"),
]