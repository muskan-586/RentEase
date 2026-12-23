
from pathlib import Path

import joblib
import pandas as pd

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PropertyForm, BookingRequestForm
from .models import Property, BookingRequest


# =====================================
# HOME PAGE + SMART RECOMMENDATIONS
# =====================================

def home(request):

    properties = Property.objects.filter(is_verified=True)

    q = request.GET.get("q", "").strip()
    property_type = request.GET.get("property_type", "")
    max_rent = request.GET.get("max_rent", "")

    if q:
        properties = properties.filter(
            Q(title__icontains=q)
            | Q(city__icontains=q)
            | Q(area__icontains=q)
            | Q(description__icontains=q)
        )

    if property_type:
        properties = properties.filter(property_type=property_type)

    if max_rent:
        try:
            properties = properties.filter(
                monthly_rent__lte=int(max_rent)
            )
        except ValueError:
            max_rent = ""

    # Smart recommendation preferences
    budget = request.GET.get("budget", "")
    preferred_city = request.GET.get("preferred_city", "").strip()
    preferred_room = request.GET.get("preferred_room", "")

    recommendations = []

    if budget or preferred_city or preferred_room:

        all_properties = Property.objects.filter(
            is_verified=True,
            available_rooms__gt=0
        )

        try:
            budget_value = int(budget) if budget else None
        except ValueError:
            budget_value = None
            budget = ""

        for prop in all_properties:

            score = 0
            reasons = []

            # Budget match: 35 points
            if budget_value:
                if prop.monthly_rent <= budget_value:
                    score += 35
                    reasons.append("Within your budget")

            # City match: 30 points
            if preferred_city:
                if prop.city.lower() == preferred_city.lower():
                    score += 30
                    reasons.append("Location matches")

            # Room match: 20 points
            if preferred_room:
                if prop.room_type == preferred_room:
                    score += 20
                    reasons.append("Room type matches")

            # Verified property: 10 points
            if prop.is_verified:
                score += 10
                reasons.append("Verified property")

            # Available rooms: 5 points
            if prop.available_rooms > 0:
                score += 5
                reasons.append("Rooms available")

            if score > 0:
                recommendations.append({
                    "property": prop,
                    "score": score,
                    "reasons": reasons
                })

        recommendations.sort(
            key=lambda item: item["score"],
            reverse=True
        )

    return render(
        request,
        "listings/home.html",
        {
            "properties": properties,
            "q": q,
            "property_type": property_type,
            "max_rent": max_rent,
            "recommendations": recommendations,
            "budget": budget,
            "preferred_city": preferred_city,
            "preferred_room": preferred_room,
        }
    )


# =====================================
# USER REGISTRATION
# =====================================

def register(request):

    if request.method == "POST":
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Registration successful!")
            return redirect("home")

    else:
        form = UserCreationForm()

    return render(
        request,
        "registration/register.html",
        {"form": form}
    )


# =====================================
# PROPERTY DETAILS + BOOKING
# =====================================

def property_detail(request, pk):

    prop = get_object_or_404(
        Property,
        pk=pk,
        is_verified=True
    )

    booking_form = BookingRequestForm()
    booking_requested = False

    if request.method == "POST":

        if not request.user.is_authenticated:
            messages.warning(
                request,
                "Please login to request a booking."
            )
            return redirect("login")

        if request.user == prop.owner:
            messages.warning(
                request,
                "You cannot book your own property."
            )
            return redirect("property_detail", pk=pk)

        booking_form = BookingRequestForm(request.POST)

        if booking_form.is_valid():

            booking, created = BookingRequest.objects.get_or_create(
                property=prop,
                customer=request.user,
                defaults={
                    "message": booking_form.cleaned_data.get(
                        "message", ""
                    )
                }
            )

            if created:
                messages.success(
                    request,
                    "Booking request sent successfully!"
                )
            else:
                messages.info(
                    request,
                    "You have already requested this property."
                )

            return redirect("property_detail", pk=pk)

    if request.user.is_authenticated:
        booking_requested = BookingRequest.objects.filter(
            property=prop,
            customer=request.user
        ).exists()

    return render(
        request,
        "listings/detail.html",
        {
            "property": prop,
            "booking_form": booking_form,
            "booking_requested": booking_requested,
        }
    )


# =====================================
# ADD PROPERTY
# =====================================

@login_required
def add_property(request):

    if request.method == "POST":
        form = PropertyForm(request.POST, request.FILES)

        if form.is_valid():
            prop = form.save(commit=False)
            prop.owner = request.user
            prop.save()

            messages.success(
                request,
                "Property submitted successfully. It will appear after verification."
            )

            return redirect("owner_dashboard")

    else:
        form = PropertyForm()

    return render(
        request,
        "listings/property_form.html",
        {"form": form}
    )


# =====================================
# OWNER DASHBOARD
# =====================================

@login_required
def owner_dashboard(request):

    properties = Property.objects.filter(
        owner=request.user
    )

    booking_requests = BookingRequest.objects.filter(
        property__owner=request.user
    ).select_related("property", "customer")

    return render(
        request,
        "listings/owner_dashboard.html",
        {
            "properties": properties,
            "booking_requests": booking_requests,
        }
    )


# =====================================
# ACCEPT / DECLINE BOOKING REQUEST
# =====================================

@login_required
def update_request(request, pk, status):

    booking = get_object_or_404(
        BookingRequest,
        pk=pk,
        property__owner=request.user
    )

    if request.method == "POST":

        if status in ["Accepted", "Declined"]:
            booking.status = status
            booking.save()

            messages.success(
                request,
                f"Booking request {status.lower()}."
            )

    return redirect("owner_dashboard")


# =====================================
# PROPERTY COMPARISON
# =====================================

def add_to_compare(request, pk):

    prop = get_object_or_404(
        Property,
        pk=pk,
        is_verified=True
    )

    compare_ids = request.session.get("compare_ids", [])

    if str(pk) not in [str(item) for item in compare_ids]:

        if len(compare_ids) >= 3:
            messages.warning(
                request,
                "You can compare a maximum of 3 properties."
            )
        else:
            compare_ids.append(pk)
            request.session["compare_ids"] = compare_ids

            messages.success(
                request,
                f"{prop.title} added to comparison."
            )

    else:
        messages.info(
            request,
            "This property is already in your comparison list."
        )

    return redirect("compare_properties")


def remove_from_compare(request, pk):

    compare_ids = request.session.get("compare_ids", [])

    compare_ids = [
        item for item in compare_ids
        if str(item) != str(pk)
    ]

    request.session["compare_ids"] = compare_ids

    messages.success(
        request,
        "Property removed from comparison."
    )

    return redirect("compare_properties")


def compare_properties(request):

    compare_ids = request.session.get("compare_ids", [])

    properties = Property.objects.filter(
        pk__in=compare_ids,
        is_verified=True
    )

    cheapest_property = None

    if properties.exists():
        cheapest_property = min(
            properties,
            key=lambda prop: prop.monthly_rent
        )

    return render(
        request,
        "listings/compare.html",
        {
            "properties": properties,
            "cheapest_property": cheapest_property,
        }
    )


# =====================================
# MACHINE LEARNING RENT PREDICTION
# =====================================

def predict_rent(request):

    prediction = None
    error_message = ""

    if request.method == "POST":

        try:
            city = request.POST.get("city", "").strip()
            area = request.POST.get("area", "").strip()
            property_type = request.POST.get("property_type", "")
            room_type = request.POST.get("room_type", "")
            amenities_count = int(
                request.POST.get("amenities_count", 0)
            )

            if not city or not area or not property_type or not room_type:
                raise ValueError("Please fill in all property details.")

            if amenities_count < 0:
                raise ValueError("Amenities count cannot be negative.")

            model_path = (
                Path(__file__).resolve().parent.parent
                / "rent_model.pkl"
            )

            if not model_path.exists():
                raise FileNotFoundError

            model = joblib.load(model_path)

            input_data = pd.DataFrame([
                {
                    "city": city,
                    "area": area,
                    "property_type": property_type,
                    "room_type": room_type,
                    "amenities_count": amenities_count,
                }
            ])

            prediction = round(
                float(model.predict(input_data)[0])
            )

        except FileNotFoundError:
            error_message = (
                "ML model not found. Please train the model first."
            )

        except (ValueError, TypeError) as error:
            error_message = str(error)

        except Exception:
            error_message = (
                "Unable to predict rent. Please check your details."
            )

    return render(
        request,
        "listings/rent_predict.html",
        {
            "prediction": prediction,
            "error_message": error_message,
        }
    )


# =====================================
# SMART RENT COMPARISON
# =====================================

def smart_rent_comparison(request, pk):

    prop = get_object_or_404(
        Property,
        pk=pk,
        is_verified=True
    )

    predicted_rent = None
    actual_rent = prop.monthly_rent
    difference = None
    percentage_difference = None
    comparison_status = ""
    error_message = ""

    try:
        model_path = (
            Path(__file__).resolve().parent.parent
            / "rent_model.pkl"
        )

        if not model_path.exists():
            raise FileNotFoundError

        model = joblib.load(model_path)

        amenities = [
            item.strip()
            for item in prop.amenities.split(",")
            if item.strip()
        ]

        amenities_count = len(amenities)

        input_data = pd.DataFrame([
            {
                "city": prop.city,
                "area": prop.area,
                "property_type": prop.property_type,
                "room_type": prop.room_type,
                "amenities_count": amenities_count,
            }
        ])

        prediction = model.predict(input_data)[0]

        predicted_rent = max(
            0,
            round(float(prediction))
        )

        difference = actual_rent - predicted_rent

        if predicted_rent > 0:
            percentage_difference = round(
                abs(difference) / predicted_rent * 100,
                2
            )

        if (
            percentage_difference is not None
            and percentage_difference <= 10
        ):
            comparison_status = "Close to predicted rent"

        elif difference < 0:
            comparison_status = "Below predicted rent"

        else:
            comparison_status = "Above predicted rent"

    except FileNotFoundError:
        error_message = (
            "ML model not found. Please train the rent prediction model first."
        )

    except Exception:
        error_message = (
            "Unable to compare rent right now. Please try again."
        )

    return render(
        request,
        "listings/smart_rent_comparison.html",
        {
            "property": prop,
            "actual_rent": actual_rent,
            "predicted_rent": predicted_rent,
            "difference": difference,
            "percentage_difference": percentage_difference,
            "comparison_status": comparison_status,
            "error_message": error_message,
        }
    )
