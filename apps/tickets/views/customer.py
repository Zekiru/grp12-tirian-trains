from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db.models import ProtectedError
from django.http import Http404, HttpResponseRedirect
from django.urls import reverse_lazy
from django.views.generic import DeleteView, DetailView, FormView, TemplateView, UpdateView

from ..forms import CustomerForm
from ..models import Customer
from ..services.customer import (
    create_customer,
    delete_customer,
    get_customer,
    list_customers,
    update_customer,
)
from ..services.ticket import list_tickets


class CustomersListView(TemplateView):
    template_name = "tickets/customers_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        params = self.request.GET

        pagination = list_customers(
            search=params.get("search"),
            customer_firstname=params.get("customer_firstname"),
            customer_lastname=params.get("customer_lastname"),
            gender=params.get("gender"),
            date_from=params.get("date_from"),
            date_to=params.get("date_to"),
            ordering=params.get("ordering", "customer_lastname"),
            request=self.request,
        )
        context["pagination"] = pagination
        context["customers"] = pagination.items
        return context


class CustomerDetailView(DetailView):
    template_name = "tickets/customer_detail.html"
    context_object_name = "customer"

    def get_object(self, queryset=None):
        try:
            return get_customer(pk=self.kwargs["pk"])
        except Customer.DoesNotExist as exc:
            raise Http404("Customer not found.") from exc

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        params = self.request.GET

        pagination = list_tickets(
            customer=str(self.object.pk),
            ordering=params.get("ordering", "-purchase_date"),
            request=self.request,
        )

        context["customer_tickets_pagination"] = pagination
        context["customer_tickets"] = pagination.items
        return context


class CustomerCreateView(FormView):
    template_name = "tickets/customer_form.html"
    form_class = CustomerForm
    success_url = reverse_lazy("tickets:customers_list")

    def form_valid(self, form):
        try:
            create_customer(**form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
            return self.form_invalid(form)
        messages.success(self.request, "Customer added.")
        return super().form_valid(form)


class CustomerUpdateView(UpdateView):
    template_name = "tickets/customer_form.html"
    form_class = CustomerForm
    context_object_name = "customer"
    success_url = reverse_lazy("tickets:customers_list")

    def get_object(self, queryset=None):
        try:
            return get_customer(pk=self.kwargs["pk"])
        except Customer.DoesNotExist as exc:
            raise Http404("Customer not found.") from exc

    def form_valid(self, form):
        try:
            self.object = update_customer(
                self.object, **form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, exc)
            return self.form_invalid(form)
        messages.success(self.request, "Customer updated.")
        return HttpResponseRedirect(self.get_success_url())


class CustomerDeleteView(DeleteView):
    template_name = "tickets/customer_confirm_delete.html"
    context_object_name = "customer"
    success_url = reverse_lazy("tickets:customers_list")

    def get_object(self, queryset=None):
        try:
            return get_customer(pk=self.kwargs["pk"])
        except Customer.DoesNotExist as exc:
            raise Http404("Customer not found.") from exc

    def form_valid(self, form):
        try:
            delete_customer(self.object)
        except ProtectedError:
            messages.error(
                self.request,
                "Cannot delete this customer because they are assigned to existing travel logs.",
            )
            return HttpResponseRedirect(self.get_success_url())
        messages.success(self.request, "Customer deleted.")
        return HttpResponseRedirect(self.get_success_url())
