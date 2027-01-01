from datetime import date
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .models import Booking, Vehicle


def home(request):
    return render(request, 'vehiclerent/home.html')


def vehicles(request):
    all_vehicles = Vehicle.objects.all()

    return render(request, 'vehiclerent/vehicles.html', {
        'vehicles': all_vehicles
    })


def book_vehicle(request, vehicle_id):
    vehicle = get_object_or_404(Vehicle, id=vehicle_id)

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return render(request, 'vehiclerent/booking.html', {
                'vehicle': vehicle,
                'error': 'Please log in first before booking.',
                'show_login_popup': True,
            })

        pickup_date = request.POST.get('pickup_date')
        return_date = request.POST.get('return_date')

        if pickup_date and return_date:
            try:
                pickup = date.fromisoformat(pickup_date)
                returning = date.fromisoformat(return_date)
            except ValueError:
                return render(request, 'vehiclerent/booking.html', {
                    'vehicle': vehicle,
                    'error': 'Please enter valid pickup and return dates.'
                })

            days = (returning - pickup).days

            if days <= 0:
                return render(request, 'vehiclerent/booking.html', {
                    'vehicle': vehicle,
                    'error': 'Return date must be after pickup date.'
                })

            total = vehicle.price_per_day * days

            Booking.objects.create(
                customer=request.user,
                vehicle=vehicle,
                pickup_date=pickup,
                return_date=returning,
                total_amount=total
            )

            return render(request, 'vehiclerent/booking.html', {
                'vehicle': vehicle,
                'success': True,
                'days': days,
                'total_amount': total
            })

        return render(request, 'vehiclerent/booking.html', {
            'vehicle': vehicle,
            'error': 'Please select both pickup and return dates.'
        })

    return render(request, 'vehiclerent/booking.html', {
        'vehicle': vehicle
    })


@login_required(login_url='login')
def my_bookings(request):
    bookings = (
        Booking.objects.filter(customer=request.user)
        .select_related('vehicle')
        .order_by('-booking_date')
    )

    return render(request, 'vehiclerent/my_bookings.html', {
        'bookings': bookings
    })


def register(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()

    return render(request, 'vehiclerent/register.html', {
        'form': form
    })


def login_user(request):
    next_url = request.POST.get('next') or request.GET.get('next') or ''

    if request.user.is_authenticated:
        return redirect('home')

    error = None

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            if next_url and url_has_allowed_host_and_scheme(
                next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
            ):
                return redirect(next_url)
            return redirect('home')

        error = 'Invalid username or password'

    return render(request, 'vehiclerent/login.html', {
        'error': error,
        'next': next_url,
    })


def logout_user(request):
    logout(request)
    return redirect('login')
