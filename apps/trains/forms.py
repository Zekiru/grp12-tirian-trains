from django import forms

from .models import Maintenance, MaintenanceCrew, Train


class TrainForm(forms.ModelForm):
    class Meta:
        model = Train
        fields = [
            "train_id",
            "model_series",
            "model_number",
            "max_speed",
            "seat_count",
            "toilet_count",
            "reclining_seats",
            "folding_tables",
            "disability_access",
            "luggage_storage",
            "vending_machines",
            "food_service",
        ]


class MaintenanceCrewForm(forms.ModelForm):
    class Meta:
        model = MaintenanceCrew
        fields = ["crew_firstname", "crew_lastname"]


class MaintenanceLogForm(forms.ModelForm):
    class Meta:
        model = Maintenance
        fields = ["train", "crew", "condition", "maintenance_date", "task", "description"]
        widgets = {
            "maintenance_date": forms.DateInput(attrs={"type": "date"}),
        }
