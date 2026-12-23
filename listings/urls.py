
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Home
    path("", views.home, name="home"),

    # Authentication
    path("register/", views.register, name="register"),
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html"
        ),
        name="login"
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    # Property
    path("property/<int:pk>/", views.property_detail, name="property_detail"),
    path("property/add/", views.add_property, name="add_property"),

    # Owner dashboard
    path("owner/", views.owner_dashboard, name="owner_dashboard"),
    path(
        "booking/<int:pk>/<str:status>/",
        views.update_request,
        name="update_request"
    ),

    # Property comparison
    path("compare/", views.compare_properties, name="compare_properties"),
    path(
        "compare/add/<int:pk>/",
        views.add_to_compare,
        name="add_to_compare"
    ),
    path(
        "compare/remove/<int:pk>/",
        views.remove_from_compare,
        name="remove_from_compare"
    ),

    # Machine Learning Rent Prediction
    path(
        "predict-rent/",
        views.predict_rent,
        name="predict_rent"
    ),

    # Smart Rent Comparison
    path(
        "smart-rent/<int:pk>/",
        views.smart_rent_comparison,
        name="smart_rent_comparison"
    ),
]
