from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.utils.crypto import get_random_string
from .models import City, Route, Schedule, TransportType, Booking, Passenger
from .forms import UserRegistrationForm, BookingForm, PassengerFormSet
import datetime

def home(request):
    cities = City.objects.all()
    transport_types = TransportType.objects.all()
    popular_routes = Route.objects.all()[:6]
    
    context = {
        'cities': cities,
        'transport_types': transport_types,
        'popular_routes': popular_routes,
    }
    return render(request, 'tickets/home.html', context)

def search_routes(request):
    if request.method == 'GET':
        source_id = request.GET.get('from')
        destination_id = request.GET.get('to')
        journey_date = request.GET.get('date')
        passengers = request.GET.get('passengers', 1)
        
        if source_id and destination_id and journey_date:
            source = get_object_or_404(City, id=source_id)
            destination = get_object_or_404(City, id=destination_id)
            
            # Convert string date to datetime object
            journey_date_obj = datetime.datetime.strptime(journey_date, '%Y-%m-%d').date()
            
            # Find routes
            routes = Route.objects.filter(
                Q(source=source) & Q(destination=destination)
            )
            
            # Find schedules for these routes on the specified date
            schedules = Schedule.objects.filter(
                route__in=routes,
                departure_time__date=journey_date_obj,
                available_seats__gte=passengers
            ).select_related('route', 'transport_type')
            
            context = {
                'schedules': schedules,
                'source': source,
                'destination': destination,
                'journey_date': journey_date,
                'passengers': passengers,
            }
            
            return render(request, 'tickets/search_results.html', context)
    
    return redirect('home')

@login_required
def book_ticket(request, schedule_id):
    schedule = get_object_or_404(Schedule, id=schedule_id)
    passengers = int(request.GET.get('passengers', 1))
    
    if request.method == 'POST':
        booking_form = BookingForm(request.POST)
        passenger_formset = PassengerFormSet(request.POST)
        
        if booking_form.is_valid() and passenger_formset.is_valid():
            # Create booking
            booking = booking_form.save(commit=False)
            booking.user = request.user
            booking.schedule = schedule
            booking.passengers = passengers
            booking.total_price = schedule.price * passengers
            booking.booking_reference = get_random_string(10).upper()
            booking.save()
            
            # Create passengers
            passengers_data = passenger_formset.save(commit=False)
            for passenger in passengers_data:
                passenger.booking = booking
                passenger.save()
            
            # Update available seats
            schedule.available_seats -= passengers
            schedule.save()
            
            messages.success(request, f'Booking confirmed! Your reference number is {booking.booking_reference}')
            return redirect('booking_confirmation', booking_reference=booking.booking_reference)
    else:
        initial_data = {
            'schedule': schedule_id,
            'passengers': passengers,
        }
        booking_form = BookingForm(initial=initial_data)
        passenger_formset = PassengerFormSet(queryset=Passenger.objects.none())
    
    context = {
        'schedule': schedule,
        'passengers': passengers,
        'booking_form': booking_form,
        'passenger_formset': passenger_formset,
        'total_price': schedule.price * passengers,
    }
    
    return render(request, 'tickets/booking.html', context)

@login_required
def booking_confirmation(request, booking_reference):
    booking = get_object_or_404(Booking, booking_reference=booking_reference, user=request.user)
    passengers = Passenger.objects.filter(booking=booking)
    
    context = {
        'booking': booking,
        'passengers': passengers,
    }
    
    return render(request, 'tickets/confirmation.html', context)

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=password)
            login(request, user)
            messages.success(request, f'Account created for {username}!')
            return redirect('home')
    else:
        form = UserRegistrationForm()
    return render(request, 'tickets/register.html', {'form': form})

def get_cities(request):
    term = request.GET.get('term', '')
    cities = City.objects.filter(name__icontains=term)[:10]
    results = [{'id': city.id, 'text': city.name} for city in cities]
    return JsonResponse(results, safe=False)