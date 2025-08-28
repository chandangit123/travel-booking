from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.contrib import messages
from .models import TravelOption, Booking
from .forms import UserRegisterForm, ProfileUpdateForm, BookingForm
from django.utils import timezone

def index(request):
    return redirect('booking:travel_list')

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful.')
            return redirect('booking:travel_list')
    else:
        form = UserRegisterForm()
    return render(request, 'booking/register.html', {'form': form})

@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect('booking:profile')
    else:
        form = ProfileUpdateForm(instance=request.user)
    return render(request, 'booking/profile.html', {'form': form})

def travel_list(request):
    # Filters & search
    qs = TravelOption.objects.filter(datetime__gte=timezone.now()).order_by('datetime')
    q = request.GET.get('q', '')
    ttype = request.GET.get('type', '')
    source = request.GET.get('source', '')
    dest = request.GET.get('destination', '')
    date = request.GET.get('date', '')

    if q:
        qs = qs.filter(Q(source__icontains=q) | Q(destination__icontains=q))
    if ttype:
        qs = qs.filter(type=ttype)
    if source:
        qs = qs.filter(source__icontains=source)
    if dest:
        qs = qs.filter(destination__icontains=dest)
    if date:
        qs = qs.filter(datetime__date=date)

    context = {
        'travels': qs,
        'filters': {
            'q': q, 'type': ttype, 'source': source, 'destination': dest, 'date': date
        }
    }
    return render(request, 'booking/travel_list.html', context)

def travel_detail(request, pk):
    travel = get_object_or_404(TravelOption, pk=pk)
    return render(request, 'booking/travel_detail.html', {'travel': travel})

@login_required
def book_travel(request, pk):
    travel = get_object_or_404(TravelOption, pk=pk)
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            num_seats = form.cleaned_data['num_seats']
            # Atomic check & update
            with transaction.atomic():
                travel = TravelOption.objects.select_for_update().get(pk=travel.pk)
                if travel.available_seats < num_seats:
                    form.add_error('num_seats', 'Not enough seats available.')
                else:
                    total_price = travel.price * num_seats
                    booking = Booking.objects.create(
                        user=request.user,
                        travel_option=travel,
                        num_seats=num_seats,
                        total_price=total_price,
                    )
                    travel.available_seats -= num_seats
                    travel.save()
                    messages.success(request, f'Booking confirmed (ID: {booking.booking_id}).')
                    return redirect('booking:my_bookings')
    else:
        form = BookingForm()
    return render(request, 'booking/booking_form.html', {'form': form, 'travel': travel})

@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-booking_date')
    return render(request, 'booking/bookings_list.html', {'bookings': bookings})

@login_required
def cancel_booking(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    if booking.status != 'CANCELLED':
        with transaction.atomic():
            booking.status = 'CANCELLED'
            booking.save()
            # return seats
            travel = TravelOption.objects.select_for_update().get(pk=booking.travel_option.pk)
            travel.available_seats += booking.num_seats
            travel.save()
            messages.success(request, f'Booking {booking.booking_id} cancelled.')
    else:
        messages.info(request, 'Booking already cancelled.')
    return redirect('booking:my_bookings')
