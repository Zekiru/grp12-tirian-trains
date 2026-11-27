
from django import forms

from .models import TrainStation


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
