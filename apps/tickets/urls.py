from django.urls import path
from .views.customer import (CustomersListView, CustomerDetailView,
                             CustomerCreateView, CustomerUpdateView, CustomerDeleteView)
from .views.ticket import (TicketsListView, TicketDetailView, TicketCreateView,
                           TicketUpdateView, TicketDeleteView)
from .views.ticket_itinerary import (TicketItinerariesListView, TicketItineraryDetailView,
                                     TicketItineraryCreateView, TicketItineraryDeleteView)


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
    path("ticket/<int:pk>/edit/", TicketUpdateView.as_view(), name="ticket_update"),
    path("ticket/<int:pk>/delete/",
         TicketDeleteView.as_view(), name="ticket_delete"),
    path('ticket_itineraries', TicketItinerariesListView.as_view(),
         name="ticket_itineraries_list"),
    path('ticket_itinerary/<int:pk>', TicketItineraryDetailView.as_view(),
         name="ticket_itinerary_detail"),
    path('ticket_itinerary/create', TicketItineraryCreateView.as_view(),
         name="ticket_itinerary_create"),
    path("ticket_itinerary/<int:pk>/delete/",
         TicketItineraryDeleteView.as_view(), name="ticket_itinerary_delete"),
]

app_name = 'tickets'
