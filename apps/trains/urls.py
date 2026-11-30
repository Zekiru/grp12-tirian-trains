from django.urls import path

from .views.crew import (
    MaintenanceCrewCreateView,
    MaintenanceCrewDeleteView,
    MaintenanceCrewDetailView,
    MaintenanceCrewListView,
    MaintenanceCrewUpdateView,
)
from .views.maintenance import (
    MaintenanceLogCreateView,
    MaintenanceLogDeleteView,
    MaintenanceLogListView,
    MaintenanceLogUpdateView,
)
from .views.trains import (
    TrainCreateView,
    TrainDeleteView,
    TrainDetailView,
    TrainListView,
    TrainUpdateView,
)

app_name = "trains"

urlpatterns = [
    # Static prefixes first (must precede <str:train_id>/)
    path("create/", TrainCreateView.as_view(), name="train_create"),
    # Maintenance Crew
    path("crew/", MaintenanceCrewListView.as_view(), name="crew_list"),
    path("crew/create/", MaintenanceCrewCreateView.as_view(), name="crew_create"),
    path("crew/<int:pk>/", MaintenanceCrewDetailView.as_view(), name="crew_detail"),
    path("crew/<int:pk>/edit/", MaintenanceCrewUpdateView.as_view(), name="crew_update"),
    path("crew/<int:pk>/delete/", MaintenanceCrewDeleteView.as_view(), name="crew_delete"),
    # Maintenance Logs
    path("maintenance/", MaintenanceLogListView.as_view(), name="maintenance_list"),
    path("maintenance/create/", MaintenanceLogCreateView.as_view(), name="maintenance_create"),
    path("maintenance/<int:pk>/edit/", MaintenanceLogUpdateView.as_view(), name="maintenance_update"),
    path("maintenance/<int:pk>/delete/", MaintenanceLogDeleteView.as_view(), name="maintenance_delete"),
    # Trains
    path("", TrainListView.as_view(), name="train_list"),
    path("<str:train_id>/", TrainDetailView.as_view(), name="train_detail"),
    path("<str:train_id>/edit/", TrainUpdateView.as_view(), name="train_update"),
    path("<str:train_id>/delete/", TrainDeleteView.as_view(), name="train_delete"),
]
