from .models import Customer


def get_customers(pk=None, customer_lastname=None, customer_firstname=None,
                  middle_initial=None, birth_date=None, gender=None):
    customers = Customer.objects.select_related(
        "pk"
        "customer_lastname",
        "customer_firstname",
        "middle_initial",
        "birth_date",
        "gender",
    ).all().order_by("pk")

    if pk:
        customers = customers.filter(pk=pk)

    if customer_lastname:
        customers = customers.filter(customer_lastname=customer_lastname)

    if customer_firstname:
        customers = customers.filter(customer_firstname=customer_firstname)

    if middle_initial:
        customers = customers.filter(middle_initial=middle_initial)

    if birth_date:
        customers = customers.filter(birth_date=birth_date)

    if gender:
        customers = customers.filter(gender=gender)

    return customers
