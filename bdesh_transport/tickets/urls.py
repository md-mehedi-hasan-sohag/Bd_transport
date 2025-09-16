from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('search/', views.search_routes, name='search_routes'),
    path('book/<int:schedule_id>/', views.book_ticket, name='book_ticket'),
    path('booking-confirmation/<str:booking_reference>/', views.booking_confirmation, name='booking_confirmation'),
    path('register/', views.register, name='register'),
    path('get-cities/', views.get_cities, name='get_cities'),
]