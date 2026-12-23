from django.contrib import admin
from .models import Property, BookingRequest

@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ("title", "owner", "property_type", "city", "monthly_rent", "available_rooms", "is_verified")
    list_filter = ("property_type", "is_verified", "city")
    search_fields = ("title", "city", "area", "owner__username")
    list_editable = ("is_verified",)

@admin.register(BookingRequest)
class BookingRequestAdmin(admin.ModelAdmin):
    list_display = ("property", "customer", "status", "created_at")
    list_filter = ("status",)
