from django.views.generic.detail import DetailView
from django.views.generic.list import ListView
from .models import Customer, Ticket, TicketItinerary


class CustomersListView(ListView):
    model = Customer
    template_name = "customers_list.html"


class CustomerDetailView(DetailView):
    model = Customer
    template_name = "customer_detail.html"


class TicketsListView(ListView):
    model = Ticket
    template_name = "tickets_list.html"


class TicketDetailView(DetailView):
    model = Ticket
    template_name = "ticket_detail.html"


class TicketItinerariesListView(ListView):
    model = TicketItinerary
    template_name = "ticket_itineraries_list.html"


class TicketItineraryDetailView(DetailView):
    model = TicketItinerary
    template_name = "ticket_itinerary_detail.html"
