from django.db import models
from django.contrib.auth.models import User
import uuid


class Transport(models.Model):

    TRANSPORT_CHOICES = [
        ('Train', 'Train'),
        ('Bus', 'Bus'),
        ('Flight', 'Flight'),
    ]

    CLASS_CHOICES = [
        ('Economy', 'Economy'),
        ('Business', 'Business'),
        ('Sleeper', 'Sleeper'),
        ('AC Chair', 'AC Chair'),
        ('AC 2 Tier', 'AC 2 Tier'),
        ('AC 3 Tier', 'AC 3 Tier'),
    ]

    transport_type = models.CharField(
        max_length=20,
        choices=TRANSPORT_CHOICES
    )

    name = models.CharField(max_length=100)

    operator = models.CharField(max_length=100)

    source = models.CharField(max_length=100)

    destination = models.CharField(max_length=100)

    boarding_point = models.CharField(max_length=150)

    dropping_point = models.CharField(max_length=150)

    departure_time = models.TimeField()

    arrival_time = models.TimeField()

    duration = models.CharField(max_length=30)

    travel_class = models.CharField(
        max_length=30,
        choices=CLASS_CHOICES
    )

    travel_date = models.DateField()

    distance = models.PositiveIntegerField(
        help_text="Distance in KM"
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    rating = models.DecimalField(
        max_digits=2,
        decimal_places=1,
        default=4.5
    )

    total_seats = models.PositiveIntegerField()

    available_seats = models.PositiveIntegerField()

    wifi = models.BooleanField(default=False)

    charging_port = models.BooleanField(default=False)

    meals = models.BooleanField(default=False)

    ac = models.BooleanField(default=True)

    image = models.ImageField(
        upload_to="transport_images/"
    )

    def __str__(self):
        return f"{self.name} ({self.transport_type})"


class Seat(models.Model):

    transport = models.ForeignKey(
        Transport,
        on_delete=models.CASCADE,
        related_name="seats"
    )

    seat_number = models.CharField(max_length=10)

    is_booked = models.BooleanField(default=False)

    class Meta:
        unique_together = ("transport", "seat_number")

    def __str__(self):
        return f"{self.transport.name} - {self.seat_number}"


class Booking(models.Model):

    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Confirmed", "Confirmed"),
        ("Cancelled", "Cancelled"),
    ]

    booking_id = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    transport = models.ForeignKey(
        Transport,
        on_delete=models.CASCADE
    )

    seats = models.ManyToManyField(Seat)

    booking_date = models.DateTimeField(
        auto_now_add=True
    )

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Confirmed"
    )

    # NEW FIELD
    qr_code = models.ImageField(
        upload_to="qr_codes/",
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.user.username} - {self.transport.name}"


class Passenger(models.Model):

    GENDER_CHOICES = [
        ("Male", "Male"),
        ("Female", "Female"),
        ("Other", "Other"),
    ]

    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE
    )

    name = models.CharField(max_length=100)

    age = models.PositiveIntegerField()

    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES
    )

    phone = models.CharField(max_length=15)

    email = models.EmailField()

    def __str__(self):
        return self.name


class Payment(models.Model):

    PAYMENT_CHOICES = [
        ("UPI", "UPI"),
        ("Credit Card", "Credit Card"),
        ("Debit Card", "Debit Card"),
        ("Net Banking", "Net Banking"),
    ]

    PAYMENT_STATUS = [
        ("Pending", "Pending"),
        ("Success", "Success"),
        ("Failed", "Failed"),
    ]

    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE
    )

    payment_method = models.CharField(
        max_length=30,
        choices=PAYMENT_CHOICES
    )

    transaction_id = models.CharField(
        max_length=100,
        unique=True
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default="Pending"
    )

    payment_date = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.transaction_id