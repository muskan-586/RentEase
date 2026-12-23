from django.conf import settings
from django.db import models

class Property(models.Model):
    PROPERTY_TYPES = [("PG", "PG"), ("HOSTEL", "Hostel"), ("HOUSE", "Rental house")]
    ROOM_TYPES = [("Single", "Single"), ("Sharing", "Sharing"), ("1BHK", "1 BHK"), ("2BHK", "2 BHK"), ("3BHK+", "3 BHK+")]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="properties")
    title = models.CharField(max_length=160)
    property_type = models.CharField(max_length=10, choices=PROPERTY_TYPES)
    room_type = models.CharField(max_length=20, choices=ROOM_TYPES)
    city = models.CharField(max_length=80)
    area = models.CharField(max_length=100)
    monthly_rent = models.PositiveIntegerField()
    deposit = models.PositiveIntegerField(default=0)
    description = models.TextField()
    amenities = models.CharField(max_length=300, blank=True, help_text="Comma-separated, e.g. Wi-Fi, Meals, Laundry")
    available_rooms = models.PositiveIntegerField(default=1)
    image = models.ImageField(upload_to="properties/", blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

class BookingRequest(models.Model):
    STATUS = [("Pending", "Pending"), ("Accepted", "Accepted"), ("Declined", "Declined")]
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name="booking_requests")
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    message = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("property", "customer")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.customer} - {self.property}"
