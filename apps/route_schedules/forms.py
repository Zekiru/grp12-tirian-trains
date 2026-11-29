
from django import forms
from .models import TrainStation, Route


class TripSearchForm(forms.Form):
    origin = forms.ModelChoiceField(
        queryset=TrainStation.objects.all(),
        required=False,
        empty_label="All Stations",
        label="Origin",
    )

    destination = forms.ModelChoiceField(
        queryset=TrainStation.objects.all(),
        required=False,
        empty_label="All Stations",
        label="Destination",
    )
class RouteForm(forms.ModelForm):

    class Meta:
        model = Route
        fields = [
            "route_name",
            "fixed_cost",
            "fixed_travel_duration",
        ]