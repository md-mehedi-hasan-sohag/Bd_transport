from django.contrib import admin
from .models import City, TransportType, Route, Schedule, Booking, Passenger

@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ['name', 'code']
    search_fields = ['name', 'code']

@admin.register(TransportType)
class TransportTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon_class']
    search_fields = ['name']

@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ['source', 'destination', 'distance', 'approximate_time']
    list_filter = ['source', 'destination']
    search_fields = ['source__name', 'destination__name']

@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ['route', 'transport_type', 'departure_time', 'price', 'available_seats']
    list_filter = ['route', 'transport_type', 'departure_time']
    search_fields = ['route__source__name', 'route__destination__name']

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['booking_reference', 'user', 'schedule', 'passengers', 'total_price', 'status']
    list_filter = ['status', 'booking_date']
    search_fields = ['booking_reference', 'user__username']

@admin.register(Passenger)
class PassengerAdmin(admin.ModelAdmin):
    list_display = ['name', 'booking', 'age', 'gender']
    list_filter = ['gender']
    search_fields = ['name', 'booking__booking_reference']