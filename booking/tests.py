from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import TravelOption, Booking
from django.utils import timezone
from decimal import Decimal

class BookingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='pass')
        self.travel = TravelOption.objects.create(
            type='BUS', source='A', destination='B',
            datetime=timezone.now() + timezone.timedelta(days=1),
            price=Decimal('100.00'), available_seats=5
        )

    def test_booking_success_and_seat_decrement(self):
        self.client.login(username='testuser', password='pass')
        url = reverse('booking:book_travel', args=[self.travel.pk])
        resp = self.client.post(url, {'num_seats': 2}, follow=True)
        self.assertEqual(resp.status_code, 200)
        self.travel.refresh_from_db()
        self.assertEqual(self.travel.available_seats, 3)
        booking = Booking.objects.get(user=self.user)
        self.assertEqual(booking.num_seats, 2)
        self.assertEqual(booking.total_price, Decimal('200.00'))

    def test_booking_overbooking_fails(self):
        self.client.login(username='testuser', password='pass')
        url = reverse('booking:book_travel', args=[self.travel.pk])
        resp = self.client.post(url, {'num_seats': 10})
        self.assertContains(resp, 'Not enough seats available')
        self.travel.refresh_from_db()
        self.assertEqual(self.travel.available_seats, 5)
