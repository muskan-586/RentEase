from django import forms
from .models import Property, BookingRequest

class PropertyForm(forms.ModelForm):
    class Meta:
        model = Property
        exclude = ["owner", "is_verified", "created_at"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "amenities": forms.TextInput(attrs={"placeholder": "Wi-Fi, Meals, Laundry"}),
        }

class BookingRequestForm(forms.ModelForm):
    class Meta:
        model = BookingRequest
        fields = ["message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 3, "placeholder": "Tell the owner when you would like to visit..."})}
