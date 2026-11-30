# 4/5
from datetime import date
from decimal import Decimal

from apps.route_schedules.models import TripSchedule
from apps.tickets.models import Customer, ItinerarySegment, Ticket, TicketItinerary


def seed_tickets(trip_schedules: dict[str, TripSchedule]) -> None:
    """
    Seed the existing 11 customers & tickets plus expanded alpha-testing customers,
    multi-leg tickets, full-loop S-Series groups, multi-hop A-Series express groups,
    and complex multi-transfer itineraries.
    """
    print("SEED[4/5] Seeding customers, tickets, itineraries, and segments...")

    # 1. Customers (existing 11 + 8 additional alpha test customers = 19 total)
    customers_data = [
        # --- Existing Customers ---
        ("lilia_vanrouge", "Lilia", "F", "Vanrouge", date(1959, 1, 1), 0),
        ("kishiar_la_orr", "Kishiar", "P", "La Orr", date(1983, 2, 9), 0),
        ("sooyoung_han", "Sooyoung", "O", "Han", date(1982, 4, 1), 1),
        ("dokja_kim", "Dokja", "R", "Kim", date(1989, 2, 15), 0),
        ("joonghuyk_yoo", "Joonghuyk", "V", "Yoo", date(1986, 8, 3), 0),
        ("soleum_kim", "Soleum", "G", "Kim", date(1987, 9, 13), 0),
        ("koharu_sakurada", "Koharu", "L", "Sakurada", date(1999, 3, 23), 1),
        ("kanna_hagiwara", "Kanna", "O", "Hagiwara", date(1987, 10, 1), 1),
        ("chiyo_tamaki", "Chiyo", "V", "Tamaki", date(1963, 2, 1), 1),
        ("ena_hasumii", "Ena", "E", "Hasumii", date(2002, 7, 3), 1),
        ("adam_grove", "Adam", "K", "Grove", date(1972, 6, 1), 0),
        # --- Expanded Alpha Testing Customers ---
        ("peter_pevensie", "Peter", "A", "Pevensie", date(1997, 5, 12), 0),
        ("susan_pevensie", "Susan", "M", "Pevensie", date(1998, 9, 4), 1),
        ("edmund_pevensie", "Edmund", "J", "Pevensie", date(2000, 11, 22), 0),
        ("lucy_pevensie", "Lucy", "E", "Pevensie", date(2002, 3, 18), 1),
        ("caspian_telmarine", "Caspian", "X", "Telmarine", date(1996, 7, 30), 0),
        ("eustace_scrubb", "Eustace", "C", "Scrubb", date(2001, 2, 14), 0),
        ("jill_pole", "Jill", "R", "Pole", date(2001, 8, 27), 1),
        ("aravis_tarkheena", "Aravis", "N", "Tarkheena", date(1999, 12, 5), 1),
    ]

    customers: dict[str, Customer] = {}
    for slug, first_name, middle_initial, last_name, birth_date, gender in customers_data:
        customer, _ = Customer.objects.update_or_create(
            customer_firstname=first_name,
            middle_initial=middle_initial,
            customer_lastname=last_name,
            birth_date=birth_date,
            defaults={"gender": gender},
        )
        customer.full_clean()
        customers[slug] = customer

    # 2. Tickets -> Ordered Itinerary Legs -> Grouped Segment Schedules
    tickets_data = [
        # ================= EXISTING 11 TICKETS =================
        # Ticket 1: Grouped 2-segment S-Series leg on train 451621 (flat $2.00, 15m)
        ("sooyoung_han", date(2026, 11, 14), [["s_dam_to_enclave", "s_enclave_to_wardrobe"]]),
        # Ticket 2: Separate S-Series legs across different trains ($2.00 + $2.00 = $4.00)
        ("adam_grove", date(2026, 11, 14), [["s_enclave_to_wardrobe"], ["s_wardrobe_to_lamppost"]]),
        # Ticket 3: Single-segment S-Series leg ($2.00)
        ("joonghuyk_yoo", date(2026, 11, 15), [["s_lamppost_to_dam"]]),
        # Ticket 4: Single-segment A-Series leg ($8.00)
        ("kishiar_la_orr", date(2026, 11, 15), [["a_enclave_to_tumms"]]),
        # Ticket 5: Grouped 2-segment A-Series leg on train 429844 ($15.00 + $13.50 = $28.50)
        ("dokja_kim", date(2026, 11, 15), [["a_enclave_to_lawn", "a_lawn_to_anvard"]]),
        # Ticket 6: Cross-series transfer (2 separate legs): S-Series ($2.00) + A-Series ($18.00) = $20.00
        ("soleum_kim", date(2026, 11, 16), [["s_dam_to_enclave"], ["a_enclave_to_aslan"]]),
        # Ticket 7: Single-segment A-Series leg ($9.50)
        ("ena_hasumii", date(2026, 11, 16), [["a_cauldron_to_christmas"]]),
        # Ticket 8: Single-segment A-Series leg ($8.50)
        ("chiyo_tamaki", date(2026, 11, 16), [["a_witch_to_stonetable"]]),
        # Ticket 9: Full 4-stop S-Series circular loop split by train changes ($2.00 + $2.00 + $2.00 = $6.00)
        (
            "kanna_hagiwara",
            date(2026, 11, 14),
            [
                ["s_dam_to_enclave", "s_enclave_to_wardrobe"],
                ["s_wardrobe_to_lamppost"],
                ["s_lamppost_to_dam"],
            ],
        ),
        # Ticket 10: Second ticket for Kanna Hagiwara ($15.00)
        ("kanna_hagiwara", date(2026, 11, 16), [["a_enclave_to_lawn"]]),
        # Ticket 11: Cross-series transfer for Koharu Sakurada ($2.00 + $8.00 = $10.00)
        ("koharu_sakurada", date(2026, 11, 16), [["s_dam_to_enclave"], ["a_enclave_to_tumms"]]),

        # ================= EXPANDED ALPHA TESTING TICKETS =================
        # Ticket 12: Peter Pevensie — Full 4-segment S-Series loop on SINGLE train 461204
        # Tests loop wrap-around (order 4 -> 1) charged once at flat $2.00, duration 35m
        (
            "peter_pevensie",
            date(2026, 11, 17),
            [
                [
                    "s2_dam_to_enclave",
                    "s2_enclave_to_wardrobe",
                    "s2_wardrobe_to_lamppost",
                    "s2_lamppost_to_dam",
                ]
            ],
        ),

        # Ticket 13: Susan Pevensie — 4-segment A-Series Northern Corridor on SINGLE train 483510
        # Mr. Tumms -> Allies' Enclave -> Cauldron Pool -> Father Christmas -> Cherry Tree
        # Variable-fare sum: $8.00 + $10.00 + $9.50 + $7.50 = $35.00, duration 3h 15m
        (
            "susan_pevensie",
            date(2026, 11, 17),
            [
                [
                    "a2_tumms_to_enclave",
                    "a2_enclave_to_cauldron",
                    "a2_cauldron_to_christmas",
                    "a2_christmas_to_cherry",
                ]
            ],
        ),

        # Ticket 14: Edmund Pevensie — 3-leg complex itinerary combining S-Series loop + 4-hop A-Series express
        # Leg 1: S-Series (Beaver's Dam -> Allies' Enclave on 461204) = $2.00
        # Leg 2: A-Series 3-hop (Allies' Enclave -> Cauldron Pool -> Father Christmas -> Cherry Tree on 483510) = $27.00
        # Total = $29.00
        (
            "edmund_pevensie",
            date(2026, 11, 17),
            [
                ["s2_dam_to_enclave"],
                ["a2_enclave_to_cauldron", "a2_cauldron_to_christmas", "a2_christmas_to_cherry"],
            ],
        ),

        # Ticket 15: Lucy Pevensie — 5-segment continuous S-Series ride (full circle + 1 extra stop) on train 461204
        # Tests multi-lap flat fare ($2.00 total) and 50m elapsed duration
        (
            "lucy_pevensie",
            date(2026, 11, 17),
            [
                [
                    "s2_dam_to_enclave",
                    "s2_enclave_to_wardrobe",
                    "s2_wardrobe_to_lamppost",
                    "s2_lamppost_to_dam",
                    "s2_dam_to_enclave_lap2",
                ]
            ],
        ),

        # Ticket 16: Caspian Telmarine — 3-segment Southern Ridge Express on train 491028
        # Father Christmas -> Witch's Camp -> The Stone Table -> Dancing Lawn ($16.00 + $8.50 + $11.00 = $35.50)
        (
            "caspian_telmarine",
            date(2026, 11, 18),
            [
                [
                    "a3_christmas_to_witch",
                    "a3_witch_to_stonetable",
                    "a3_stonetable_to_lawn",
                ]
            ],
        ),

        # Ticket 17: Eustace Scrubb — 3-leg multi-day cross-series expedition
        # Leg 1 (Nov 19 morning): A-Series Southern Ridge (Witch's Camp -> Stone Table -> Dancing Lawn on 491028) = $19.50
        # Leg 2 (Nov 19 afternoon): A-Series Return (Dancing Lawn -> Allies' Enclave on 402938) = $15.00
        # Leg 3 (Nov 20 morning): A-Series Eastern Feeder (Cherry Tree -> Cauldron Pool -> Allies' Enclave on 411827) = $24.00
        # Total = $58.50
        (
            "eustace_scrubb",
            date(2026, 11, 18),
            [
                ["a3_witch_to_stonetable", "a3_stonetable_to_lawn"],
                ["a4_lawn_to_enclave"],
                ["a4_cherry_to_cauldron", "a4_cauldron_to_enclave"],
            ],
        ),

        # Ticket 18: Jill Pole — Afternoon 3-stop S-Series shuttle on train 472915 (flat $2.00, 25m)
        # The Wardrobe -> The Lamp Post -> Beaver's Dam -> Allies' Enclave
        (
            "jill_pole",
            date(2026, 11, 18),
            [
                [
                    "s3_wardrobe_to_lamppost",
                    "s3_lamppost_to_dam",
                    "s3_dam_to_enclave",
                ]
            ],
        ),

        # Ticket 19: Aravis Tarkheena — 3-leg A-Series + S-Series transfer on Nov 19
        # Leg 1: Anvard -> Dancing Lawn -> Allies' Enclave on train 402938 ($13.50 + $15.00 = $28.50)
        # Leg 2: Beaver's Dam -> Allies' Enclave on train 472915 ($2.00)
        # Total = $30.50
        (
            "aravis_tarkheena",
            date(2026, 11, 18),
            [
                ["a4_anvard_to_lawn", "a4_lawn_to_enclave"],
                ["s3_dam_to_enclave"],
            ],
        ),

        # Ticket 20: Lilia Vanrouge (previously had 0 tickets) — Multi-leg VIP return itinerary
        # Leg 1: Allies' Enclave -> Cauldron Pool -> Father Christmas on train 483510 ($19.50)
        # Leg 2: Cherry Tree -> Cauldron Pool -> Allies' Enclave on train 411827 ($24.00)
        # Total = $43.50
        (
            "lilia_vanrouge",
            date(2026, 11, 17),
            [
                ["a2_enclave_to_cauldron", "a2_cauldron_to_christmas"],
                ["a4_cherry_to_cauldron", "a4_cauldron_to_enclave"],
            ],
        ),

        # Ticket 21: Dokja Kim (2nd ticket) — Full 4-hop Northern Corridor + S-Series loop extension
        # Leg 1: Mr. Tumms -> Allies' Enclave -> Cauldron Pool on train 483510 ($18.00)
        # Leg 2: Beaver's Dam -> Allies' Enclave -> The Wardrobe -> The Lamp Post on train 461204 (flat $2.00)
        # Total = $20.00
        (
            "dokja_kim",
            date(2026, 11, 17),
            [
                ["a2_tumms_to_enclave", "a2_enclave_to_cauldron"],
                ["s2_dam_to_enclave", "s2_enclave_to_wardrobe", "s2_wardrobe_to_lamppost"],
            ],
        ),
    ]

    for customer_slug, purchase_date, itinerary_groups in tickets_data:
        customer = customers[customer_slug]
        target_structure = [
            (
                trip_order,
                [
                    (segment_order, trip_schedules[key].pk)
                    for segment_order, key in enumerate(segment_keys, start=1)
                ],
            )
            for trip_order, segment_keys in enumerate(itinerary_groups, start=1)
        ]

        # Idempotent lookup: reuse existing ticket if customer, purchase_date, and grouped segments match
        ticket = next(
            (
                candidate
                for candidate in Ticket.objects.filter(customer=customer, purchase_date=purchase_date)
                if [
                    (
                        leg.trip_order,
                        list(leg.segments.order_by("segment_order").values_list("segment_order", "schedule_id")),
                    )
                    for leg in candidate.ticket_itineraries.order_by("trip_order")
                ]
                == target_structure
            ),
            None,
        )

        if ticket is None:
            ticket = Ticket.objects.create(
                customer=customer,
                purchase_date=purchase_date,
                total_cost=Decimal("0.00"),
            )
            ticket.full_clean()

        for trip_order, segment_keys in enumerate(itinerary_groups, start=1):
            itinerary, _ = TicketItinerary.objects.get_or_create(
                ticket=ticket,
                trip_order=trip_order,
            )
            itinerary.full_clean()

            for segment_order, key in enumerate(segment_keys, start=1):
                segment, _ = ItinerarySegment.objects.update_or_create(
                    itinerary=itinerary,
                    segment_order=segment_order,
                    defaults={"schedule": trip_schedules[key]},
                )
                segment.full_clean()

    print(
        f"      OK - {Customer.objects.count()} Customers, "
        f"{Ticket.objects.count()} Tickets, "
        f"{TicketItinerary.objects.count()} TicketItineraries, "
        f"{ItinerarySegment.objects.count()} ItinerarySegments."
    )
