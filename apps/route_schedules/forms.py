
from django import forms

from .models import TrainStation, Route, RouteStation, SSeries, ASeries, ASeriesLink, TripSchedule

from .services import get_trip_path, train_matches_route

class TripSearchForm(forms.Form):
    ORDERING_CHOICES = [
        ("trip_date", "Date (Earliest)"),
        ("-trip_date", "Date (Latest)"),
        ("departure_time", "Departure (Asc)"),
        ("-departure_time", "Departure (Desc)"),
        ("trip_cost", "Cost (Low to High)"),
        ("-trip_cost", "Cost (High to Low)"),
        ("trip_duration", "Duration (Shortest)"),
        ("-trip_duration", "Duration (Longest)"),
    ]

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

    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
    )
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
    )
    min_cost = forms.DecimalField(
        required=False, min_value=0, decimal_places=2,
        widget=forms.NumberInput(attrs={"step": "0.01", "style": "width: 6.5rem;"}),
    )
    max_cost = forms.DecimalField(
        required=False, min_value=0, decimal_places=2,
        widget=forms.NumberInput(attrs={"step": "0.01", "style": "width: 6.5rem;"}),
    )
    ordering = forms.ChoiceField(required=False, choices=ORDERING_CHOICES)

    def clean(self):
        cleaned = super().clean()
        date_from, date_to = cleaned.get("date_from"), cleaned.get("date_to")
        if date_from and date_to and date_from > date_to:
            self.add_error("date_to", "End date must be on or after the start date.")

        min_cost, max_cost = cleaned.get("min_cost"), cleaned.get("max_cost")
        if min_cost is not None and max_cost is not None and min_cost > max_cost:
            self.add_error("max_cost", "Max cost must be at least the min cost.")
        return cleaned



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

        train = cleaned_data.get("train")
        route = cleaned_data.get("route")
        origin = cleaned_data.get("origin_station")
        destination = cleaned_data.get("destination_station")

        if train and route and not train_matches_route(train, route):
            self.add_error(
                "train",
                f"Train {train.train_id} (series {train.model_series}) cannot run on {route}."
            )

        if origin and destination and origin == destination:
            self.add_error(
                "destination_station",
                "Origin and destination cannot be the same station."
            )
        elif route and origin and destination:
            if get_trip_path(route, origin, destination) is None:
                self.add_error(
                    "destination_station",
                    f"{destination} cannot be reached from {origin} on {route}."
                )
        return cleaned_data
