from django import forms
from .models import Customer, Ticket, TicketItinerary


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['first_name', 'last_name',
                  'middle_initial', 'birth_date', 'gender']


class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['customer', 'purchase_date']


class TicketItineraryForm(forms.ModelForm):
    class Meta:
        model = TicketItinerary
        fields = ['ticket', 'schedule', 'trip_order']
