
from django import forms

from .models import TrainStation, Route, RouteStation, SSeries, ASeries, ASeriesLink, TripSchedule


class TripSearchForm(forms.Form):
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"placeholder": "Train ID, route, station..."}),
    )
    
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

class TrainStationForm(forms.ModelForm):

    route = forms.ModelChoiceField(
        queryset=Route.objects.all(),
        required=True,
        label="Route",
    )

    class Meta:
        model = TrainStation
        fields = [
            "station_name",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance.pk:
            self.fields["route"].required = False

    def save(self, commit=True):
        from django.db import transaction

        station = super().save(commit=False)
        route = self.cleaned_data.get("route")

        if commit:
            with transaction.atomic():
                station.save()

                if route:
                    RouteStation.objects.get_or_create(
                        route=route,
                        station=station,
                    )

        return station


class RouteStationForm(forms.ModelForm):

    class Meta:
        model = RouteStation
        fields = [
            "route",
            "station",
        ]


class SSeriesForm(forms.ModelForm):

    class Meta:
        model = SSeries
        fields = [
            "s_station",
            "route_order",
        ]
    def clean_s_station(self):
        station = self.cleaned_data["s_station"]

        if ASeries.objects.filter(a_station=station).exists():
            raise forms.ValidationError(
                "This station is already classified as A-Series."
            )

        return station

class ASeriesForm(forms.ModelForm):
    class Meta:
        model = ASeries
        fields = [
            "a_station",
        ]

    def clean_a_station(self):
        station = self.cleaned_data["a_station"]

        if SSeries.objects.filter(s_station=station).exists():
            raise forms.ValidationError(
                "This station is already classified as S-Series."
            )

        return station

class ASeriesLinkForm(forms.ModelForm):

    class Meta:
        model = ASeriesLink
        fields = [
            "a_origin",
            "a_destination",
            "travel_cost",
            "travel_duration",
            "bidirectional",
        ]

    def clean(self):
        cleaned_data = super().clean()

        origin = cleaned_data.get("a_origin")
        destination = cleaned_data.get("a_destination")

        if origin and destination and origin == destination:
            self.add_error(
                "a_destination",
                "Origin and destination cannot be the same station."
            )

        return cleaned_data


class TripScheduleForm(forms.ModelForm):

    class Meta:
        model = TripSchedule
        fields = [
            "train",
            "route",
            "origin_station",
            "destination_station",
            "trip_date",
            "departure_time",
            "arrival_time",
            "trip_cost",
        ]

        widgets = {
            "trip_date": forms.DateInput(
                attrs={"type": "date"}
            ),
            "departure_time": forms.TimeInput(
                attrs={"type": "time"}
            ),
            "arrival_time": forms.TimeInput(
                attrs={"type": "time"}
            ),
        }

    def clean(self):
        cleaned_data = super().clean()

        origin = cleaned_data.get("origin_station")
        destination = cleaned_data.get("destination_station")

        if origin and destination and origin == destination:
            self.add_error(
                "destination_station",
                "Origin and destination cannot be the same station."
            )

        return cleaned_data
