from .crew import (
    MaintenanceCrewCreateView,
    MaintenanceCrewDeleteView,
    MaintenanceCrewDetailView,
    MaintenanceCrewListView,
    MaintenanceCrewUpdateView,
)
from .maintenance import (
    MaintenanceLogCreateView,
    MaintenanceLogDeleteView,
    MaintenanceLogListView,
    MaintenanceLogUpdateView,
)
from .trains import (
    TrainCreateView,
    TrainDeleteView,
    TrainDetailView,
    TrainListView,
    TrainUpdateView,
)

__all__ = [
    "MaintenanceCrewCreateView",
    "MaintenanceCrewDeleteView",
    "MaintenanceCrewDetailView",
    "MaintenanceCrewListView",
    "MaintenanceCrewUpdateView",
    "MaintenanceLogCreateView",
    "MaintenanceLogDeleteView",
    "MaintenanceLogListView",
    "MaintenanceLogUpdateView",
    "TrainCreateView",
    "TrainDeleteView",
    "TrainDetailView",
    "TrainListView",
    "TrainUpdateView",
]
