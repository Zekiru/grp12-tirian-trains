from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import Http404, HttpResponseRedirect
from django.urls import reverse, reverse_lazy
from django.views.generic import DeleteView, FormView, TemplateView, UpdateView

from ..forms import MaintenanceLogForm
from ..models import Maintenance
from ..services.maintenance import (
    create_maintenance_log,
    delete_maintenance_log,
    get_maintenance_log,
    list_maintenance_logs,
    update_maintenance_log,
)


class MaintenanceLogListView(TemplateView):
    template_name = "trains/maintenance_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        params = self.request.GET

        pagination = list_maintenance_logs(
            search=params.get("search"),
            train_id=params.get("train_id"),
            crew_pk=params.get("crew_pk"),
            condition=params.get("condition"),
            date_from=params.get("date_from"),
            date_to=params.get("date_to"),
            ordering=params.get("ordering", "-maintenance_date"),
            request=self.request,
        )
        context["pagination"] = pagination
        context["logs"] = pagination.items
        return context


class MaintenanceLogCreateView(FormView):
    template_name = "trains/maintenance_form.html"
    form_class = MaintenanceLogForm
    success_url = reverse_lazy("trains:maintenance_list")

    def form_valid(self, form):
        try:
            create_maintenance_log(**form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
            return self.form_invalid(form)
        messages.success(self.request, "Maintenance log recorded.")
        return super().form_valid(form)


class MaintenanceLogUpdateView(UpdateView):
    template_name = "trains/maintenance_form.html"
    form_class = MaintenanceLogForm
    context_object_name = "log"
    success_url = reverse_lazy("trains:maintenance_list")

    def get_object(self, queryset=None):
        try:
            return get_maintenance_log(pk=self.kwargs["pk"])
        except Maintenance.DoesNotExist as exc:
            raise Http404("Maintenance log not found.") from exc

    def form_valid(self, form):
        try:
            self.object = update_maintenance_log(self.object, **form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
            return self.form_invalid(form)
        messages.success(self.request, "Maintenance log updated.")
        return HttpResponseRedirect(self.get_success_url())


class MaintenanceLogDeleteView(DeleteView):
    template_name = "trains/maintenance_confirm_delete.html"
    context_object_name = "log"
    success_url = reverse_lazy("trains:maintenance_list")

    def get_object(self, queryset=None):
        try:
            return get_maintenance_log(pk=self.kwargs["pk"])
        except Maintenance.DoesNotExist as exc:
            raise Http404("Maintenance log not found.") from exc

    def form_valid(self, form):
        delete_maintenance_log(self.object)
        messages.success(self.request, "Maintenance log deleted.")
        return HttpResponseRedirect(self.get_success_url())


class MaintenanceLogCreateView(FormView):
    template_name = "trains/maintenance_form.html"
    form_class = MaintenanceLogForm
    success_url = reverse_lazy("trains:maintenance_list")

    def get_initial(self):
        initial = super().get_initial()
        train_pk = self.request.GET.get("train")
        if train_pk and train_pk.isdigit():
            initial["train"] = int(train_pk)
        return initial

    def form_valid(self, form):
        try:
            log = create_maintenance_log(**form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
            return self.form_invalid(form)
        messages.success(self.request, "Maintenance log recorded.")
        if self.request.GET.get("train"):
            return HttpResponseRedirect(
                reverse("trains:train_detail", kwargs={"train_id": log.train.train_id})
            )
        return super().form_valid(form)
