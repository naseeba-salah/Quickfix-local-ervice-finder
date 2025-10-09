from django.shortcuts import render
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.http import JsonResponse
from .models import Booking

def home(request):
    return render(request, "web2.html")

def register_user(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        email = request.POST.get("email")
        if User.objects.filter(username=username).exists():
            return JsonResponse({"error": "Username already exists"}, status=400)
        user = User.objects.create_user(username=username, password=password, email=email)
        return JsonResponse({"message": "User registered successfully"})
    return JsonResponse({"error": "Invalid request"}, status=400)

def login_user(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return JsonResponse({"message": "Login successful"})
        return JsonResponse({"error": "Invalid credentials"}, status=400)
    return JsonResponse({"error": "Invalid request"}, status=400)

def book_service(request):
    if request.method == "POST":
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Login required"}, status=403)
        booking = Booking.objects.create(
            customer=request.user,
            service_id=request.POST.get("service_id"),
            provider_id=request.POST.get("provider_id"),
            date=request.POST.get("date"),
            address=request.POST.get("address"),
            special_requests=request.POST.get("special_requests", "")
        )
        return JsonResponse({"message": "Booking created", "booking_id": booking.id})
    return JsonResponse({"error": "Invalid request"}, status=400)
