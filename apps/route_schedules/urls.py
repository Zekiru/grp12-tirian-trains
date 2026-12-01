
from django.urls import path
from . import views

app_name = "route_schedules"

urlpatterns = [
    path("", views.trip_schedule_list, name="trip_schedule_list"),
    path("trips/create/", views.create_trip_schedule_view, name="create_trip_schedule"),
    path("trips/<int:schedule_id>/", views.trip_schedule_detail, name="trip_schedule_detail"),
    path("trips/<int:schedule_id>/edit/", views.update_trip_schedule_view, name="update_trip_schedule"),
    path("trips/<int:schedule_id>/delete/", views.delete_trip_schedule_view, name="delete_trip_schedule"),
    path("stations/", views.train_station_list, name="train_station_list"),
    path("stations/create/", views.create_train_station_view, name="create_train_station"),
    path("stations/<int:station_id>/", views.train_station_detail, name="train_station_detail"),
    path("stations/<int:station_id>/edit/", views.update_train_station_view, name="update_train_station"),
    path("routes/", views.route_list, name="route_list"),
    path("routes/create/", views.create_route_view, name="create_route"),
    path("routes/<str:route_name>/", views.route_detail, name="route_detail"),
    path("routes/<str:route_name>/edit/", views.update_route_view, name="update_route"),
]
