import uuid
import qrcode
from django.core.mail import EmailMessage

from io import BytesIO
from email.mime.base import MIMEBase
from email import encoders
from django.core.mail import EmailMultiAlternatives

from django.template.loader import render_to_string

from django.conf import settings

from django.core.files import File
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages

import qrcode
from io import BytesIO
from django.core.files.base import ContentFile
from django.conf import settings
import base64

from .models import (
    Transport,
    Seat,
    Booking,
    Passenger,
    Payment
)
from django.http import HttpResponse

from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch


# =====================================
# HOME
# =====================================
def home(request):
    return render(request, "login.html")


# =====================================
# REGISTER
# =====================================
def register(request):

    if request.method == "POST":

        username = request.POST.get("username")
        email = request.POST.get("email")
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        if password1 != password2:
            messages.error(request, "Passwords do not match")
            return redirect("home")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect("home")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return redirect("home")

        User.objects.create_user(
            username=username,
            email=email,
            password=password1
        )

        messages.success(
            request,
            "Registration Successful. Please Login."
        )

    return redirect("home")


# =====================================
# LOGIN
# =====================================
def user_login(request):

    if request.method == "POST":

        email = request.POST.get("email")
        password = request.POST.get("password")

        try:
            user_obj = User.objects.get(email=email)
            username = user_obj.username

        except User.DoesNotExist:

            messages.error(
                request,
                "Invalid Email or Password"
            )

            return redirect("home")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user:

            login(request, user)
            return redirect("dashboard")

        messages.error(
            request,
            "Invalid Email or Password"
        )

    return redirect("home")


# =====================================
# LOGOUT
# =====================================
@login_required(login_url="home")
def user_logout(request):

    logout(request)
    return redirect("home")


# =====================================
# DASHBOARD
# =====================================
@login_required(login_url="home")
def dashboard(request):

    recent_bookings = Booking.objects.filter(
        user=request.user
    ).order_by("-booking_date")[:5]

    transports = Transport.objects.filter(
        available_seats__gt=0
    )

    return render(
        request,
        "dashboard.html",
        {
            "recent_bookings": recent_bookings,
            "transports": transports,
        }
    )


# =====================================
# SEARCH RESULTS
# =====================================
@login_required(login_url="home")
def book_ticket(request):

    source = request.GET.get("source")
    destination = request.GET.get("destination")
    travel_date = request.GET.get("date")
    transport_type = request.GET.get("transport_type")

    transports = Transport.objects.all()

    if source:
        transports = transports.filter(source=source)

    if destination:
        transports = transports.filter(destination=destination)

    if travel_date:
        transports = transports.filter(travel_date=travel_date)

    if transport_type:
        transports = transports.filter(
            transport_type=transport_type
        )

    return render(
        request,
        "search_results.html",
        {
            "transports": transports,
            "source": source,
            "destination": destination,
            "travel_date": travel_date,
            "transport_type": transport_type,
        }
    )


# =====================================
# SEAT SELECTION
# =====================================
@login_required(login_url="home")
def seat_selection(request, transport_id):

    transport = get_object_or_404(
        Transport,
        id=transport_id
    )

    seats = Seat.objects.filter(
        transport=transport
    )

    return render(
        request,
        "seat_selection.html",
        {
            "transport": transport,
            "seats": seats,
        }
    )


# =====================================
# PASSENGER DETAILS
# =====================================
@login_required(login_url="home")
def passenger_details(request, transport_id):

    transport = get_object_or_404(
        Transport,
        id=transport_id
    )

    if request.method == "POST":

        seat_ids = request.POST.getlist("seats")

        if not seat_ids:

            messages.error(
                request,
                "Please select at least one seat."
            )

            return redirect(
                "seat_selection",
                transport_id=transport.id
            )

        selected_seats = Seat.objects.filter(
            id__in=seat_ids
        )

        return render(
            request,
            "passenger_details.html",
            {
                "transport": transport,
                "selected_seats": selected_seats,
                "seat_ids": seat_ids,
            }
        )

    return redirect(
        "seat_selection",
        transport_id=transport.id
    )




@login_required(login_url="home")
def payment(request, transport_id):

    transport = get_object_or_404(
        Transport,
        id=transport_id
    )

    # Generate Dynamic UPI QR
    amount = transport.price

    upi_link = (
        f"upi://pay?"
        f"pa={settings.UPI_ID}"
        f"&pn={settings.UPI_NAME}"
        f"&am={amount}"
        f"&cu=INR"
    )

    qr = qrcode.make(upi_link)

    buffer = BytesIO()

    qr.save(buffer, format="PNG")

    qr_base64 = base64.b64encode(
        buffer.getvalue()
    ).decode()

    if request.method == "POST":

        context = {

            "transport": transport,

            "name": request.POST.get("name"),
            "age": request.POST.get("age"),
            "gender": request.POST.get("gender"),
            "phone": request.POST.get("phone"),
            "email": request.POST.get("email"),

            "seat_ids": request.POST.getlist("seat_ids"),

            "qr_code": qr_base64,
            "upi_id": settings.UPI_ID,
            "amount": amount,

        }

        return render(
            request,
            "payment.html",
            context
        )

    return redirect(
        "passenger_details",
        transport_id=transport.id
    )

# =====================================
# TICKET CONFIRMATION
# =====================================
@login_required(login_url="home")
def ticket_confirmation(request, transport_id):

    transport = get_object_or_404(
        Transport,
        id=transport_id
    )

    if request.method == "POST":

        seat_ids = request.POST.getlist("seat_ids")

        selected_seats = Seat.objects.filter(
            id__in=seat_ids
        )

        seat_count = selected_seats.count()

        total_amount = transport.price * seat_count

        booking = Booking.objects.create(
            user=request.user,
            transport=transport,
            total_amount=total_amount,
            status="Confirmed"
        )

        booking.seats.set(selected_seats)

        passenger = Passenger.objects.create(
            booking=booking,
            name=request.POST.get("name"),
            age=request.POST.get("age"),
            gender=request.POST.get("gender"),
            phone=request.POST.get("phone"),
            email=request.POST.get("email")
        )

        payment = Payment.objects.create(
            booking=booking,
            payment_method=request.POST.get("payment_method"),
            transaction_id=str(uuid.uuid4())[:12],
            amount=total_amount,
            payment_status="Success"
        )
         
# =====================================
# GENERATE QR CODE
# =====================================

        seat_numbers = ", ".join(
            selected_seats.values_list(
                "seat_number",
                flat=True
            )
        )

        qr_data = f"""
        TravelEase Ticket

        Booking ID : {booking.booking_id}

        Passenger : {passenger.name}

        Transport : {transport.name}

        Operator : {transport.operator}

        Route : {transport.source} → {transport.destination}

        Boarding : {transport.boarding_point}

        Dropping : {transport.dropping_point}

        Travel Date : {transport.travel_date}

        Departure : {transport.departure_time}

        Arrival : {transport.arrival_time}

        Seats : {seat_numbers}

        Amount : ₹{booking.total_amount}

        Status : {booking.status}
        """

        qr = qrcode.QRCode(
            version=1,
            box_size=10,
            border=4
        )

        qr.add_data(qr_data)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")

        buffer = BytesIO()

        img.save(buffer, format="PNG")
        buffer.seek(0)

        filename = f"{booking.booking_id}.png"

        booking.qr_code.save(
            filename,
            File(buffer),
            save=True
        )

        for seat in selected_seats:
            seat.is_booked = True
            seat.save()

        transport.available_seats -= seat_count
        transport.save()

                # =====================================
        # SEND EMAIL
        # =====================================

        # =====================================
# SEND HTML EMAIL
# =====================================

        html_message = render_to_string(
            "email_template.html",
            {
                "booking": booking,
                "transport": transport,
                "passenger": passenger,
                "payment": payment,
                "seat_numbers": seat_numbers,
            }
        )

        email = EmailMultiAlternatives(
            subject="Your TravelEase Ticket",
            body=f"""
        Hello {passenger.name},

        Your booking has been confirmed.

        Booking ID: {booking.booking_id}

        Thank you for choosing TravelEase.
        """,
            from_email=f"TravelEase <{settings.DEFAULT_FROM_EMAIL}>",
            to=[passenger.email],
        )

        email.attach_alternative(
            html_message,
            "text/html"
        )

        # =====================================
        # ATTACH PDF TICKET
        # =====================================

        pdf = generate_ticket_pdf(
            booking,
            passenger,
            payment
        )

        email.attach(
            f"Ticket_{booking.booking_id}.pdf",
            pdf,
            "application/pdf"
        )

        # =====================================
        # ATTACH QR CODE
        # =====================================

        if booking.qr_code:
            email.attach_file(
                booking.qr_code.path
            )

        # =====================================
        # SEND EMAIL
        # =====================================

        email.send(fail_silently=False)

        return render(
            request,
            "ticket_confirmation.html",
            {
                "booking": booking,
                "transport": transport,
                "passenger": passenger,
                "payment": payment,
                "seats": selected_seats,
            }
        )

    return redirect("dashboard")
# =====================================
# MY TICKETS
# =====================================
@login_required(login_url="home")
def my_tickets(request):

    bookings = Booking.objects.filter(
        user=request.user
    ).order_by("-booking_date")

    return render(
        request,
        "my_tickets.html",
        {
            "bookings": bookings
        }
    )

from django.db import transaction

@login_required(login_url="home")
@transaction.atomic
def cancel_ticket(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        user=request.user
    )

    if booking.status == "Cancelled":
        return redirect("my_tickets")

    booking.status = "Cancelled"
    booking.save()

    seats = booking.seats.all()

    for seat in seats:
        seat.is_booked = False
        seat.save()

    transport = booking.transport

    transport.available_seats += seats.count()
    transport.save()

    messages.success(
        request,
        "Ticket cancelled successfully."
    )

    return redirect("my_tickets")
# =====================================
# PROFILE
# =====================================
@login_required(login_url="home")
def profile(request):

    return render(
        request,
        "profile.html"
    )

def generate_ticket_pdf(booking, passenger, payment):

    buffer = BytesIO()

    doc = SimpleDocTemplate(buffer)

    styles = getSampleStyleSheet()

    elements = []

    elements.append(
        Paragraph(
            "<b><font size=20>TravelEase Ticket</font></b>",
            styles["Title"]
        )
    )

    elements.append(Spacer(1,20))

    seats = ", ".join(
        booking.seats.values_list(
            "seat_number",
            flat=True
        )
    )

    data = [

        ["Booking ID", str(booking.booking_id)],

        ["Passenger", passenger.name],

        ["Phone", passenger.phone],

        ["Email", passenger.email],

        ["Transport", booking.transport.name],

        ["Route",
         f"{booking.transport.source} ➜ {booking.transport.destination}"],

        ["Travel Date",
         str(booking.transport.travel_date)],

        ["Departure",
         str(booking.transport.departure_time)],

        ["Arrival",
         str(booking.transport.arrival_time)],

        ["Seats", seats],

        ["Amount",
         f"₹ {payment.amount}"],

    ]

    table = Table(data)

    table.setStyle(TableStyle([
        ("GRID",(0,0),(-1,-1),1,colors.grey),
        ("BACKGROUND",(0,0),(0,-1),colors.lightgrey),
    ]))

    elements.append(table)

    doc.build(elements)

    pdf = buffer.getvalue()

    buffer.close()

    return pdf

@login_required(login_url="home")
def download_ticket_pdf(request, booking_id):

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        user=request.user
    )

    passenger = Passenger.objects.get(
        booking=booking
    )

    payment = Payment.objects.get(
        booking=booking
    )

    pdf = generate_ticket_pdf(
        booking,
        passenger,
        payment
    )

    response = HttpResponse(
        pdf,
        content_type="application/pdf"
    )

    response["Content-Disposition"] = (
        f'attachment; filename="Ticket_{booking.booking_id}.pdf"'
    )

    return response