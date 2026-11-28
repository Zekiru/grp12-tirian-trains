from django import forms
from .models import Customer, Ticket, TicketItinerary


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['customer_lastname', 'customer_firstname',
                  'middle_initial', 'birth_date', 'gender']


class CustomerSearchForm(forms.Form):
    customer_id = forms.ModelChoiceField(
        queryset=Customer.objects.values("id").distinct(),
        required=False,
        empty_label="All IDs",
        label="Customer ID",
    )

    customer_lastname = forms.ModelChoiceField(
        queryset=Customer.objects.values("customer_lastname").distinct(),
        required=False,
        empty_label="All Last Names",
        label="Last Name",
    )

    customer_firstname = forms.ModelChoiceField(
        queryset=Customer.objects.values("customer_firstname").distinct(),
        required=False,
        empty_label="All First Names",
        label="First Name",
    )

    middle_initial = forms.ModelChoiceField(
        queryset=Customer.objects.values("middle_initial").distinct(),
        required=False,
        empty_label="All Middle Initials",
        label="Middle Initial",
    )

    birth_date = forms.ModelChoiceField(
        queryset=Customer.objects.values("birth_date").distinct(),
        required=False,
        empty_label="All Birth Dates",
        label="Birth Date",
    )

    gender = forms.ModelChoiceField(
        queryset=Customer.objects.values("gender").distinct(),
        required=False,
        empty_label="All Genders",
        label="Gender",
    )


class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['customer', 'purchase_date']

        widgets = {
            'purchase_date': forms.DateInput(attrs={'type': 'date'}),
        }


class TicketItineraryForm(forms.ModelForm):
    class Meta:
        model = TicketItinerary
        fields = ['ticket', 'schedule', 'trip_order']
