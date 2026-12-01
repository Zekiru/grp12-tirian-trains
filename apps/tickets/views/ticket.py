from multiprocessing import context

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import ProtectedError, Prefetch
from django.http import Http404, HttpResponseRedirect
from django.urls import reverse, reverse_lazy
from django.views.generic import DeleteView, DetailView, FormView, TemplateView, UpdateView

from ..forms import TicketForm
from ..models import Customer, Ticket, ItinerarySegment, TicketItinerary
from ..services.ticket import (
    create_ticket,
    delete_ticket,
    get_ticket,
    list_tickets,
    update_ticket,
)
# from ..services.maintenance import list_maintenance_logs


class TicketsListView(TemplateView):
    template_name = "tickets/tickets_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        params = self.request.GET

        ordering = (
            params.get("purchase_date")
            or params.get("total_cost")
            or params.get("ticket_id")
            or "id"
        )


        pagination = list_tickets(
            search=params.get("search"),
            customer=params.get("customer"),
            date_from=params.get("date_from"),
            date_to=params.get("date_to"),
            ordering=ordering,
            request=self.request,
        )

        context["pagination"] = pagination
        context["tickets"] = pagination.items
        context["customers"] = Customer.objects.all()
        return context


class TicketDetailView(DetailView):
    template_name = "tickets/ticket_detail.html"
    context_object_name = "ticket"

    def get_object(self, queryset=None):
        try:
            return get_ticket(pk=self.kwargs["pk"])
        except Ticket.DoesNotExist as exc:
            raise Http404("Ticket not found.") from exc

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        params = self.request.GET

        pagination = list_tickets(
            customer=str(self.object.customer_id),
            ordering=params.get("ordering", "-purchase_date"),
            request=self.request,
        )

        context["customer_tickets_pagination"] = pagination
        context["customer_tickets"] = pagination.items
        
        segments_qs = (
            ItinerarySegment.objects.select_related(
                "schedule__train",
                "schedule__origin_station",
                "schedule__destination_station",
            )
            .order_by("segment_order")
        )
        context["ticket_itineraries"] = (
            TicketItinerary.objects.filter(ticket=self.object)
            .prefetch_related(Prefetch("segments", queryset=segments_qs))
            .order_by("trip_order")
        )

        return context


class TicketCreateView(FormView):
    template_name = "tickets/ticket_form.html"
    form_class = TicketForm
    success_url = reverse_lazy("tickets:tickets_list")

    def form_valid(self, form):
        try:
            ticket = create_ticket(**form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
            return self.form_invalid(form)
        messages.success(self.request, "Ticket created.")
        
        if ticket and ticket.pk:
            self.success_url = reverse("tickets:ticket_detail", kwargs={"pk": ticket.pk})

        return super().form_valid(form)


class TicketUpdateView(UpdateView):
    template_name = "tickets/ticket_form.html"
    form_class = TicketForm
    context_object_name = "ticket"
    success_url = reverse_lazy("tickets:tickets_list")

    def get_object(self, queryset=None):
        try:
            return get_ticket(pk=self.kwargs["pk"])
        except Ticket.DoesNotExist as exc:
            raise Http404("Ticket not found.") from exc

    def form_valid(self, form):
        try:
            self.object = update_ticket(
                self.object, **form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
            return self.form_invalid(form)
        messages.success(self.request, "Ticket updated.")
        return HttpResponseRedirect(self.get_success_url())


class TicketDeleteView(DeleteView):
    template_name = "tickets/ticket_confirm_delete.html"
    context_object_name = "ticket"
    success_url = reverse_lazy("tickets:tickets_list")

    def get_object(self, queryset=None):
        try:
            return get_ticket(pk=self.kwargs["pk"])
        except Ticket.DoesNotExist as exc:
            raise Http404("Ticket not found.") from exc

    def form_valid(self, form):
        try:
            delete_ticket(self.object)
        except ProtectedError:
            messages.error(
                self.request,
                "Cannot delete this ticket because it is assigned to existing travel logs.",
            )
            return HttpResponseRedirect(self.get_success_url())
        messages.success(self.request, "Ticket deleted.")
        return HttpResponseRedirect(self.get_success_url())
