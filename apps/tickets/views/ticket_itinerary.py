from django.contrib import messages
from django.db.models import Max
from django.core.exceptions import ValidationError
from django.http import Http404, HttpResponseRedirect
from django.urls import reverse, reverse_lazy
from django.views.generic import DeleteView, FormView

from ..forms import TicketItineraryForm
from ..models import TicketItinerary
from ..services.ticket_itinerary import (
    create_itinerary,
    delete_itinerary,
    get_itinerary,
)

class TicketItineraryCreateView(FormView):
    template_name = "tickets/ticket_itinerary_form.html"
    form_class = TicketItineraryForm
    success_url = reverse_lazy("tickets:tickets_list")

    def get_initial(self):
        initial = super().get_initial()
        ticket_id = self.request.GET.get("ticket")
        if ticket_id and ticket_id.isdigit():
            tid = int(ticket_id)
            initial["ticket"] = tid
            next_order = (
                TicketItinerary.objects.filter(ticket_id=tid)
                .aggregate(m=Max("trip_order"))["m"]
                or 0
            ) + 1
            initial["trip_order"] = next_order
        return initial

    def form_valid(self, form):
        try:
            itinerary = create_itinerary(**form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
            return self.form_invalid(form)

        messages.success(self.request, "Itinerary recorded.")
        return HttpResponseRedirect(
            reverse("tickets:ticket_detail", kwargs={"pk": itinerary.ticket.pk})
        )


class TicketItineraryDeleteView(DeleteView):
    template_name = "tickets/ticket_itinerary_confirm_delete.html"
    context_object_name = "itinerary"
    success_url = reverse_lazy("tickets:tickets_list")

    def get_object(self, queryset=None):
        try:
            return get_itinerary(pk=self.kwargs["pk"])
        except TicketItinerary.DoesNotExist as exc:
            raise Http404("Itinerary not found.") from exc

    def get_success_url(self):
        if self.request.GET.get("next") == "ticket":
            return reverse("tickets:ticket_detail", kwargs={"pk": self.object.ticket.pk})
        return super().get_success_url()

    def form_valid(self, form):
        delete_itinerary(self.object)
        messages.success(self.request, "Itinerary deleted.")
        return HttpResponseRedirect(self.get_success_url())

