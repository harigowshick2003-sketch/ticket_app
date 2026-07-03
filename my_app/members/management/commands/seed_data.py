import random

from datetime import date, timedelta, time

from django.core.management.base import BaseCommand

from members.models import Transport


class Command(BaseCommand):

    help = "Seed Transport Data"

    def handle(self, *args, **kwargs):

        transport_data = [

            # ===================== TRAINS =====================

            ("Shatabdi Express", "Train", "Chennai", "Bangalore"),
            ("Brindavan Express", "Train", "Chennai", "Bangalore"),
            ("Lalbagh Express", "Train", "Bangalore", "Chennai"),
            ("Kaveri Express", "Train", "Chennai", "Mysore"),
            ("Vaigai Express", "Train", "Chennai", "Madurai"),
            ("Pandian Express", "Train", "Chennai", "Madurai"),
            ("Tejas Express", "Train", "Chennai", "Coimbatore"),
            ("Cheran Express", "Train", "Chennai", "Coimbatore"),
            ("Nilgiri Express", "Train", "Chennai", "Coimbatore"),
            ("West Coast Express", "Train", "Chennai", "Mangalore"),
            ("Duronto Express", "Train", "Chennai", "Delhi"),
            ("Rajdhani Express", "Train", "Chennai", "Delhi"),
            ("Tamil Nadu Express", "Train", "Delhi", "Chennai"),
            ("Coromandel Express", "Train", "Chennai", "Kolkata"),
            ("Howrah Mail", "Train", "Chennai", "Kolkata"),
            ("Charminar Express", "Train", "Chennai", "Hyderabad"),
            ("Hyderabad Express", "Train", "Hyderabad", "Chennai"),
            ("Konark Express", "Train", "Chennai", "Visakhapatnam"),
            ("Garib Rath", "Train", "Chennai", "Mumbai"),
            ("Netravati Express", "Train", "Mumbai", "Mangalore"),

            # ===================== BUSES =====================

            ("KSRTC Airavat", "Bus", "Bangalore", "Chennai"),
            ("SETC Deluxe", "Bus", "Chennai", "Madurai"),
            ("Parveen Travels", "Bus", "Chennai", "Coimbatore"),
            ("SRM Travels", "Bus", "Chennai", "Bangalore"),
            ("KPN Travels", "Bus", "Chennai", "Salem"),
            ("YBM Travels", "Bus", "Chennai", "Tirunelveli"),
            ("Orange Travels", "Bus", "Hyderabad", "Bangalore"),
            ("VRL Travels", "Bus", "Bangalore", "Goa"),
            ("SRS Travels", "Bus", "Bangalore", "Mangalore"),
            ("National Travels", "Bus", "Chennai", "Pondicherry"),
            ("Rathimeena Travels", "Bus", "Madurai", "Chennai"),
            ("ABT Express", "Bus", "Coimbatore", "Chennai"),
            ("IntrCity SmartBus", "Bus", "Hyderabad", "Chennai"),
            ("RedBus Premium", "Bus", "Goa", "Mumbai"),
            ("Neeta Travels", "Bus", "Mumbai", "Pune"),

            # ===================== FLIGHTS =====================

            ("IndiGo 6E201", "Flight", "Chennai", "Bangalore"),
            ("IndiGo 6E451", "Flight", "Chennai", "Hyderabad"),
            ("IndiGo 6E302", "Flight", "Chennai", "Mumbai"),
            ("IndiGo 6E701", "Flight", "Chennai", "Delhi"),
            ("IndiGo 6E998", "Flight", "Chennai", "Goa"),
            ("Air India AI542", "Flight", "Delhi", "Chennai"),
            ("Air India AI672", "Flight", "Mumbai", "Chennai"),
            ("Air India AI876", "Flight", "Bangalore", "Delhi"),
            ("Air India Express IX181", "Flight", "Chennai", "Kochi"),
            ("SpiceJet SG405", "Flight", "Chennai", "Coimbatore"),
            ("SpiceJet SG221", "Flight", "Hyderabad", "Chennai"),
            ("Akasa Air QP102", "Flight", "Mumbai", "Goa"),
            ("Akasa Air QP210", "Flight", "Bangalore", "Mumbai"),
            ("Vistara UK822", "Flight", "Delhi", "Bangalore"),
            ("Vistara UK955", "Flight", "Delhi", "Hyderabad"),
            ("Alliance Air 9I503", "Flight", "Chennai", "Madurai"),
            ("AirAsia I51743", "Flight", "Chennai", "Pune"),
            ("AirAsia I51768", "Flight", "Bangalore", "Goa"),
            ("Star Air OG113", "Flight", "Hyderabad", "Bangalore"),
            ("IndiGo 6E902", "Flight", "Kolkata", "Chennai"),
        ]

        created_count = 0

        for name, transport_type, source, destination in transport_data:

                if transport_type == "Train":
                    image = "transport_images/train.jpg"
                elif transport_type == "Bus":
                     image = "transport_images/bus.jpg"
                else:
                    image = "transport_images/flight.jpg"

                transport, created = Transport.objects.get_or_create(

                    name=name,
                    transport_type=transport_type,
                    source=source,
                    destination=destination,

                   defaults={

    "operator": name.split()[0],

    "travel_date": date.today() + timedelta(days=random.randint(1,30)),

    "departure_time": time(
        random.randint(0,23),
        random.choice([0,15,30,45])
    ),

    "arrival_time": time(
        random.randint(0,23),
        random.choice([0,15,30,45])
    ),

    "boarding_point": f"{source} Central",

    "dropping_point": f"{destination} Central",

    "duration": f"{random.randint(2,20)}h {random.choice([0,15,30,45])}m",

    "distance": random.randint(100,2500),

    "travel_class": random.choice([
        "Sleeper",
        "AC Chair",
        "AC 2 Tier",
        "AC 3 Tier",
        "Economy",
        "Business",
    ]),

    "total_seats": 0,

    "available_seats": 0,

    "price": random.randint(500,5000),

    "rating": round(random.uniform(3.8,5.0),1),

    "wifi": random.choice([True, False]),

    "charging_port": random.choice([True, False]),

    "meals": random.choice([True, False]),

    "ac": True,

    "image": image,
},
                )

                if created:
                    created_count += 1

                self.stdout.write(
                    self.style.SUCCESS(
                        f"\n✅ Successfully added {created_count} new transports."
                    )
                )

                self.stdout.write(
                    self.style.WARNING(
                        "🪑 Seats were automatically created by signals.py"
                    )
                )