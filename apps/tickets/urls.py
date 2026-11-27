from django.urls import path
from .views import CustomersListView, CustomerDetailView, TicketsListView, TicketDetailView, TicketItinerariesListView, TicketItineraryDetailView

urlpatterns = [
    path('customers', CustomersListView.as_view(), name="customers_list"),
    path('customer/<int:pk>', CustomerDetailView.as_view(), name="customer_detail"),
    path('tickets', TicketsListView.as_view(), name="tickets_list"),
    path('ticket/<int:pk>', TicketDetailView.as_view(), name="ticket_detail"),
    path('ticket_itineraries', TicketItinerariesListView.as_view(),
         name="ticket_itineraries_list"),
    path('ticket_itinerary/<int:pk>', TicketItineraryDetailView.as_view(),
         name="ticket_itinerary_detial"),
]

app_name = 'tickets'
