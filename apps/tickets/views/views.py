from django.views.generic.detail import DetailView
from django.views.generic.list import ListView
from django.views.generic.edit import CreateView, UpdateView
from ..models import Customer, Ticket, TicketItinerary
from ..forms import CustomerForm, CustomerSearchForm, TicketForm, TicketItineraryForm
from ..services.services import get_customers


class CustomersListView(ListView):
    model = Customer
    template_name = "tickets/customers_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        form = CustomerSearchForm(self.request.GET or None)
        if form.is_valid():
            pk = form.cleaned_data["customer_id"]
            customer_lastname = form.cleaned_data["customer_lastname"]
            customer_firstname = form.cleaned_data["customer_firstname"]
            middle_initial = form.cleaned_data["middle_initial"]
            birth_date = form.cleaned_data["birth_date"]
            gender = form.cleaned_data["gender"]
            context['customers'] = get_customers(
                pk, customer_lastname, customer_firstname, middle_initial, birth_date, gender)
        else:
            context['customers'] = Customer.objects.all().order_by("pk")
        context['form'] = CustomerSearchForm(self.request.GET or None)
        return context


class CustomerDetailView(DetailView):
    model = Customer
    template_name = "customer_detail.html"


class CustomerCreateView(CreateView):
    model = Customer
    template_name = "customer_detail.html"
    form_class = CustomerForm


class TicketsListView(ListView):
    model = Ticket
    template_name = "tickets_list.html"


class TicketDetailView(DetailView):
    model = Ticket
    template_name = "ticket_detail.html"


class TicketCreateView(CreateView):
    model = Ticket
    template_name = "ticket_detail.html"
    form_class = TicketForm


class TicketItinerariesListView(ListView):
    model = TicketItinerary
    template_name = "ticket-itineraries_list.html"


class TicketItineraryDetailView(DetailView):
    model = TicketItinerary
    template_name = "ticket-itinerary_detail.html"


class TicketItineraryCreateView(CreateView):
    model = TicketItinerary
    template_name = "ticket-itinerary_detail.html"
    form_class = TicketItineraryForm
