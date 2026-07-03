from django.urls import path
from . import views


urlpatterns = [

    path("", views.home, name="home"),

    path("register/", views.register, name="register"),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),

    path("dashboard/", views.dashboard, name="dashboard"),

    path(
        "book-ticket/",
        views.book_ticket,
        name="book_ticket"
    ),

    path(
        "seat-selection/<int:transport_id>/",
        views.seat_selection,
        name="seat_selection"
    ),

    path(
    "my-tickets/",
    views.my_tickets,
    name="my_tickets"
     ),

    path(
    "profile/",
    views.profile,
    name="profile"
     ),

    path(
    "passenger-details/<int:transport_id>/",
    views.passenger_details,
    name="passenger_details",
     ),
     path(
    "payment/<int:transport_id>/",
    views.payment,
    name="payment",
     ),
     path(
    "ticket-confirmation/<int:transport_id>/",
    views.ticket_confirmation,
    name="ticket_confirmation",
     ),
     path(
    "cancel-ticket/<int:booking_id>/",
    views.cancel_ticket,
    name="cancel_ticket",
     ),
     path(
    "download-ticket/<int:booking_id>/",
    views.download_ticket_pdf,
    name="download_ticket_pdf"
     ),

]
