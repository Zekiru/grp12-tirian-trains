from django.urls import path
from .views.customer import (CustomersListView, CustomerDetailView,
                             CustomerCreateView, CustomerUpdateView, CustomerDeleteView)
from .views.views import (TicketsListView, TicketDetailView, TicketCreateView,
                          TicketItinerariesListView, TicketItineraryDetailView, TicketItineraryCreateView)

urlpatterns = [
    path('customers', CustomersListView.as_view(), name="customers_list"),
    path('customer/<int:pk>', CustomerDetailView.as_view(), name="customer_detail"),
    path('customer/create', CustomerCreateView.as_view(), name="customer_create"),
    path("customer/<int:pk>/edit/",
         CustomerUpdateView.as_view(), name="customer_update"),
    path("customer/<int:pk>/delete/",
         CustomerDeleteView.as_view(), name="customer_delete"),
    path('tickets', TicketsListView.as_view(), name="tickets_list"),
    path('ticket/<int:pk>', TicketDetailView.as_view(), name="ticket_detail"),
    path('ticket/create', TicketCreateView.as_view(), name="ticket_create"),
    path('ticket_itineraries', TicketItinerariesListView.as_view(),
         name="ticket-itineraries_list"),
    path('ticket_itinerary/<int:pk>', TicketItineraryDetailView.as_view(),
         name="ticket-itinerary_detial"),
    path('ticket_itinerary/create', TicketItineraryCreateView.as_view(),
         name="ticket-itinerary_create"),
]

app_name = 'tickets'
