from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from datetime import date

class City(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=3, unique=True)
    
    def __str__(self):
        return self.name

class TransportType(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    icon_class = models.CharField(max_length=50, default='fas fa-bus')
    
    def __str__(self):
        return self.name

class Route(models.Model):
    source = models.ForeignKey(City, on_delete=models.CASCADE, related_name='departure_routes')
    destination = models.ForeignKey(City, on_delete=models.CASCADE, related_name='arrival_routes')
    distance = models.IntegerField(help_text="Distance in kilometers")
    approximate_time = models.CharField(max_length=50, help_text="e.g., 5-7 hours")
    transport_types = models.ManyToManyField(TransportType)
    
    def __str__(self):
        return f"{self.source} to {self.destination}"

class Schedule(models.Model):
    route = models.ForeignKey(Route, on_delete=models.CASCADE)
    transport_type = models.ForeignKey(TransportType, on_delete=models.CASCADE)
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    available_seats = models.IntegerField(validators=[MinValueValidator(0)])
    
    def __str__(self):
        return f"{self.route} - {self.departure_time}"

class Booking(models.Model):
    BOOKING_STATUS = (
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE)
    passengers = models.IntegerField(validators=[MinValueValidator(1)])
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    booking_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=BOOKING_STATUS, default='pending')
    booking_reference = models.CharField(max_length=10, unique=True)
    
    def __str__(self):
        return f"Booking #{self.booking_reference} - {self.user.username}"

class Passenger(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='passenger_details')
    name = models.CharField(max_length=100)
    age = models.IntegerField()
    gender = models.CharField(max_length=10, choices=(('male', 'Male'), ('female', 'Female'), ('other', 'Other')))
    
    def __str__(self):
        return self.name