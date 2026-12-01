from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import Http404, HttpResponseRedirect
from django.urls import reverse, reverse_lazy
from django.views.generic import DeleteView, FormView, TemplateView, DetailView

from ..forms import TicketItineraryForm
from ..models import TicketItinerary
from ..services.ticket_itinerary import (
    create_itinerary,
    delete_itinerary,
    get_itinerary,
    list_itineraries,
    list_schedules,
)


class TicketItinerariesListView(TemplateView):
    template_name = "tickets/ticket_itineraries_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        params = self.request.GET

        pagination = list_itineraries(
            search=params.get("search"),
            ticket_pk=params.get("ticket_pk"),
            cost_from=params.get("cost_from"),
            cost_to=params.get("cost_to"),
            duration_from=params.get("duration_from"),
            duration_to=params.get("duration_to"),
            ordering=params.get("ordering", "-ticket_pk"),
            request=self.request,
        )
        context["pagination"] = pagination
        context["itineraries"] = pagination.items
        return context


class TicketItineraryDetailView(DetailView):
    template_name = "tickets/ticket_itinerary_detail.html"
    context_object_name = "itinerary"

    def get_object(self, queryset=None):
        try:
            return get_itinerary(ticket_itinerary_id=self.kwargs["ticket_itinerary_id"])
        except TicketItinerary.DoesNotExist as exc:
            raise Http404("Itinerary not found.") from exc

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["schedules_pagination"] = list_schedules(
            ticket_itinerary_pk=self.object.pk,
            request=self.request,
        )
        return context


class TicketItineraryCreateView(FormView):
    template_name = "tickets/ticket_itinerary_form.html"
    form_class = TicketItineraryForm
    success_url = reverse_lazy("tickets:ticket_itineraries_list")

    def form_valid(self, form):
        try:
            create_itinerary(**form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
            return self.form_invalid(form)
        messages.success(self.request, "Itinerary recorded.")
        return super().form_valid(form)


class TicketItineraryDeleteView(DeleteView):
    template_name = "tickets/ticket_itinerary_confirm_delete.html"
    context_object_name = "itinerary"
    success_url = reverse_lazy("tickets:ticket_itineraries_list")

    def get_object(self, queryset=None):
        try:
            return get_itinerary(pk=self.kwargs["pk"])
        except TicketItinerary.DoesNotExist as exc:
            raise Http404("Itinerary not found.") from exc

    def form_valid(self, form):
        delete_itinerary(self.object)
        messages.success(self.request, "Itinerary deleted.")
        return HttpResponseRedirect(self.get_success_url())


class TicketItineraryCreateView(FormView):
    template_name = "tickets/ticket_itinerary_form.html"
    form_class = TicketItineraryForm
    success_url = reverse_lazy("tickets:ticket_itineraries_list")

    # def get_initial(self):
    #     initial = super().get_initial()
    #     train_pk = self.request.GET.get("train")
    #     if train_pk and train_pk.isdigit():
    #         initial["train"] = int(train_pk)
    #     return initial

    def form_valid(self, form):
        try:
            itinerary = create_itinerary(**form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
            return self.form_invalid(form)
        messages.success(self.request, "Itinerary recorded.")
        if self.request.GET.get("ticket"):
            return HttpResponseRedirect(
                reverse("tickets:ticket_detail", kwargs={
                        "ticket_pk": itinerary.ticket.id})
            )
        return super().form_valid(form)
