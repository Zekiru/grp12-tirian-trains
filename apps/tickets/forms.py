from django import forms
from .models import Customer, Ticket, TicketItinerary, GENDER


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['customer_lastname', 'customer_firstname',
                  'middle_initial', 'birth_date', 'gender']
        widgets = {
            'birth_date': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d',
            ),
        }

class CustomerSearchForm(forms.Form):
    customer_id = forms.ChoiceField(required=False, label="Customer ID")
    customer_lastname = forms.ChoiceField(required=False, label="Last Name")
    customer_firstname = forms.ChoiceField(required=False, label="First Name")
    middle_initial = forms.ChoiceField(required=False, label="Middle Initial")
    birth_date = forms.ChoiceField(required=False, label="Birth Date")
    gender = forms.ChoiceField(required=False, label="Gender")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["customer_id"].choices = self._build_choices(
            "pk", "All IDs")
        self.fields["customer_lastname"].choices = self._build_choices(
            "customer_lastname", "All Last Names")
        self.fields["customer_firstname"].choices = self._build_choices(
            "customer_firstname", "All First Names")
        self.fields["middle_initial"].choices = self._build_choices(
            "middle_initial", "All Middle Initials")
        self.fields["birth_date"].choices = self._build_choices(
            "birth_date", "All Birth Dates")
        self.fields["gender"].choices = [("", "All Genders")] + GENDER

    @staticmethod
    def _build_choices(field, empty_label):
        values = (
            Customer.objects.order_by(field)
            .values_list(field, flat=True)
            .distinct()
        )
        return [("", empty_label)] + [(v, v) for v in values if v not in (None, "")]


class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['customer', 'purchase_date']

        widgets = {
            'purchase_date': forms.DateInput(
                attrs={'type': 'date'},
                format='%Y-%m-%d',
            ),
        }


class TicketItineraryForm(forms.ModelForm):
    class Meta:
        model = TicketItinerary
        fields = ['ticket', 'trip_order']
