from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Transport, Seat


@receiver(post_save, sender=Transport)
def create_seats(sender, instance, created, **kwargs):

    print("Signal Fired!")

    if not created:
        return

    print("Creating Seats...")

    seats = []

    # ==========================
    # BUS (2+2)
    # A1 A2 | A3 A4
    # ==========================
    if instance.transport_type == "Bus":

        rows = 10  # 10 rows × 4 = 40 seats

        for row in range(rows):

            letter = chr(65 + row)  # A, B, C...

            seats.extend([
                Seat(transport=instance, seat_number=f"{letter}1"),
                Seat(transport=instance, seat_number=f"{letter}2"),
                Seat(transport=instance, seat_number=f"{letter}3"),
                Seat(transport=instance, seat_number=f"{letter}4"),
            ])

        total = len(seats)

    # ==========================
    # TRAIN (2+3)
    # A1 A2 | A3 A4 A5
    # ==========================
    elif instance.transport_type == "Train":

        rows = 15  # 15 × 5 = 75 seats

        for row in range(rows):

            letter = chr(65 + row)

            seats.extend([
                Seat(transport=instance, seat_number=f"{letter}1"),
                Seat(transport=instance, seat_number=f"{letter}2"),
                Seat(transport=instance, seat_number=f"{letter}3"),
                Seat(transport=instance, seat_number=f"{letter}4"),
                Seat(transport=instance, seat_number=f"{letter}5"),
            ])

        # Keep only 72 seats
        seats = seats[:72]

        total = len(seats)

    # ==========================
    # FLIGHT (3+3)
    # 1A 1B 1C | 1D 1E 1F
    # ==========================
    elif instance.transport_type == "Flight":

        rows = 30  # 30 × 6 = 180 seats

        letters = ["A", "B", "C", "D", "E", "F"]

        for row in range(1, rows + 1):

            for letter in letters:

                seats.append(
                    Seat(
                        transport=instance,
                        seat_number=f"{row}{letter}"
                    )
                )

        total = len(seats)

    # ==========================
    # DEFAULT
    # ==========================
    else:

        total = instance.total_seats or 40

        for i in range(1, total + 1):

            seats.append(
                Seat(
                    transport=instance,
                    seat_number=f"S{i}"
                )
            )

    # ==========================
    # SAVE SEATS
    # ==========================

    Seat.objects.bulk_create(seats)

    instance.total_seats = total
    instance.available_seats = total
    instance.save(update_fields=["total_seats", "available_seats"])

    print(f"{total} seats created successfully.")