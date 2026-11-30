from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import ProtectedError
from django.http import Http404, HttpResponseRedirect
from django.urls import reverse_lazy
from django.views.generic import DeleteView, DetailView, FormView, TemplateView, UpdateView

from ..forms import TrainForm
from ..models import Train
from ..services.maintenance import list_maintenance_logs
from ..services.trains import (
    create_train,
    delete_train,
    get_train,
    list_trains,
    update_train,
)


def _parse_optional_int(value: str | None) -> int | None:
    if value and value.strip().isdigit():
        return int(value.strip())
    return None


class TrainListView(TemplateView):
    template_name = "trains/train_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        params = self.request.GET

        pagination = list_trains(
            search=params.get("search"),
            model_series=params.get("model_series"),
            model_number=params.get("model_number"),
            min_speed=_parse_optional_int(params.get("min_speed")),
            max_speed=_parse_optional_int(params.get("max_speed")),
            min_seats=_parse_optional_int(params.get("min_seats")),
            reclining_seats=params.get("reclining_seats"),
            folding_tables=params.get("folding_tables"),
            disability_access=params.get("disability_access"),
            luggage_storage=params.get("luggage_storage"),
            vending_machines=params.get("vending_machines"),
            food_service=params.get("food_service"),
            ordering=params.get("ordering", "train_id"),
            request=self.request,
        )
        context["pagination"] = pagination
        context["trains"] = pagination.items
        return context


class TrainDetailView(DetailView):
    template_name = "trains/train_detail.html"
    context_object_name = "train"

    def get_object(self, queryset=None):
        try:
            return get_train(train_id=self.kwargs["train_id"])
        except Train.DoesNotExist as exc:
            raise Http404("Train not found.") from exc

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["logs_pagination"] = list_maintenance_logs(
            train_pk=self.object.pk,
            request=self.request,
        )
        return context


class TrainCreateView(FormView):
    template_name = "trains/train_form.html"
    form_class = TrainForm
    success_url = reverse_lazy("trains:train_list")

    def form_valid(self, form):
        try:
            create_train(**form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
            return self.form_invalid(form)
        messages.success(self.request, "Train created.")
        return super().form_valid(form)


class TrainUpdateView(UpdateView):
    template_name = "trains/train_form.html"
    form_class = TrainForm
    context_object_name = "train"
    success_url = reverse_lazy("trains:train_list")

    def get_object(self, queryset=None):
        try:
            return get_train(train_id=self.kwargs["train_id"])
        except Train.DoesNotExist as exc:
            raise Http404("Train not found.") from exc

    def form_valid(self, form):
        try:
            self.object = update_train(self.object, **form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
            return self.form_invalid(form)
        messages.success(self.request, "Train updated.")
        return HttpResponseRedirect(self.get_success_url())


class TrainDeleteView(DeleteView):
    template_name = "trains/train_confirm_delete.html"
    context_object_name = "train"
    success_url = reverse_lazy("trains:train_list")

    def get_object(self, queryset=None):
        try:
            return get_train(train_id=self.kwargs["train_id"])
        except Train.DoesNotExist as exc:
            raise Http404("Train not found.") from exc

    def form_valid(self, form):
        try:
            delete_train(self.object)
        except ProtectedError:
            messages.error(
                self.request,
                "Cannot delete this train because it is assigned to existing trip schedules.",
            )
            return HttpResponseRedirect(self.get_success_url())
        messages.success(self.request, "Train deleted.")
        return HttpResponseRedirect(self.get_success_url())
