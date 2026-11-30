from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import ProtectedError
from django.http import Http404, HttpResponseRedirect
from django.urls import reverse_lazy
from django.views.generic import DeleteView, DetailView, FormView, TemplateView, UpdateView

from ..forms import MaintenanceCrewForm
from ..models import MaintenanceCrew
from ..services.crew import (
    create_maintenance_crew,
    delete_maintenance_crew,
    get_maintenance_crew,
    list_maintenance_crew,
    update_maintenance_crew,
)
from ..services.maintenance import list_maintenance_logs


class MaintenanceCrewListView(TemplateView):
    template_name = "trains/crew_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        params = self.request.GET

        pagination = list_maintenance_crew(
            search=params.get("search"),
            crew_firstname=params.get("crew_firstname"),
            crew_lastname=params.get("crew_lastname"),
            ordering=params.get("ordering", "crew_lastname"),
            request=self.request,
        )
        context["pagination"] = pagination
        context["crew_members"] = pagination.items
        return context


class MaintenanceCrewDetailView(DetailView):
    template_name = "trains/crew_detail.html"
    context_object_name = "crew"

    def get_object(self, queryset=None):
        try:
            return get_maintenance_crew(pk=self.kwargs["pk"])
        except MaintenanceCrew.DoesNotExist as exc:
            raise Http404("Maintenance crewmate not found.") from exc

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["logs_pagination"] = list_maintenance_logs(
            crew_pk=self.object.pk,
            request=self.request,
        )
        return context


class MaintenanceCrewCreateView(FormView):
    template_name = "trains/crew_form.html"
    form_class = MaintenanceCrewForm
    success_url = reverse_lazy("trains:crew_list")

    def form_valid(self, form):
        try:
            create_maintenance_crew(**form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
            return self.form_invalid(form)
        messages.success(self.request, "Maintenance crewmate added.")
        return super().form_valid(form)


class MaintenanceCrewUpdateView(UpdateView):
    template_name = "trains/crew_form.html"
    form_class = MaintenanceCrewForm
    context_object_name = "crew"
    success_url = reverse_lazy("trains:crew_list")

    def get_object(self, queryset=None):
        try:
            return get_maintenance_crew(pk=self.kwargs["pk"])
        except MaintenanceCrew.DoesNotExist as exc:
            raise Http404("Maintenance crewmate not found.") from exc

    def form_valid(self, form):
        try:
            self.object = update_maintenance_crew(self.object, **form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
            return self.form_invalid(form)
        messages.success(self.request, "Maintenance crewmate updated.")
        return HttpResponseRedirect(self.get_success_url())


class MaintenanceCrewDeleteView(DeleteView):
    template_name = "trains/crew_confirm_delete.html"
    context_object_name = "crew"
    success_url = reverse_lazy("trains:crew_list")

    def get_object(self, queryset=None):
        try:
            return get_maintenance_crew(pk=self.kwargs["pk"])
        except MaintenanceCrew.DoesNotExist as exc:
            raise Http404("Maintenance crewmate not found.") from exc

    def form_valid(self, form):
        try:
            delete_maintenance_crew(self.object)
        except ProtectedError:
            messages.error(
                self.request,
                "Cannot delete this crewmate because they are assigned to existing maintenance logs.",
            )
            return HttpResponseRedirect(self.get_success_url())
        messages.success(self.request, "Maintenance crewmate deleted.")
        return HttpResponseRedirect(self.get_success_url())
