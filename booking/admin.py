from django.contrib import admin
from .models import TravelOption, Booking

@admin.register(TravelOption)
class TravelOptionAdmin(admin.ModelAdmin):
    list_display = ('travel_id','type','source','destination','datetime','price','available_seats')
    list_filter = ('type','source','destination')
    search_fields = ('source','destination')

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('booking_id','user','travel_option','num_seats','total_price','status','booking_date')
    list_filter = ('status','booking_date')
