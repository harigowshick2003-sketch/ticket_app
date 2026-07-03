from django.contrib import admin
from .models import Transport, Seat, Booking, Passenger, Payment

admin.site.register(Transport)
admin.site.register(Seat)
admin.site.register(Booking)
admin.site.register(Passenger)
admin.site.register(Payment)