from django.urls import path
from .views import (
    RegistrationView, LoginView, logout_view, home,
    ServiceListView, service_detail, book_service,
    customer_dashboard, provider_dashboard, booking_detail,
    update_booking_status, add_review
)

urlpatterns = [
    # Authentication URLs
    path('', home, name="home"),
    path('register/', RegistrationView.as_view(), name="register"),
    path('login/', LoginView.as_view(), name="login"),
    path('logout/', logout_view, name="logout"),
    
    # Service URLs
    path('services/', ServiceListView.as_view(), name="service_list"),
    path('services/<int:service_id>/', service_detail, name="service_detail"),
    path('services/<int:service_id>/book/', book_service, name="book_service"),
    
    # Dashboard URLs
    path('dashboard/customer/', customer_dashboard, name="customer_dashboard"),
    path('dashboard/provider/', provider_dashboard, name="provider_dashboard"),
    
    # Booking URLs
    path('bookings/<int:booking_id>/', booking_detail, name="booking_detail"),
    path('bookings/<int:booking_id>/update-status/', update_booking_status, name="update_booking_status"),
    
    # Review URLs
    path('bookings/<int:booking_id>/review/', add_review, name="add_review"),
]
