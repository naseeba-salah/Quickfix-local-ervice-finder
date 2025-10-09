from django.shortcuts import render
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from .models import Service, ServiceProvider, Booking, Review

def home(request):
    return render(request, "web2.html")

@csrf_exempt
@require_http_methods(["POST"])
def register_user(request):
    try:
        data = json.loads(request.body)
        username = data.get("username")
        password = data.get("password")
        email = data.get("email")
        first_name = data.get("first_name")
        last_name = data.get("last_name")
        user_type = data.get("user_type")
        
        if User.objects.filter(username=username).exists():
            return JsonResponse({"error": "Username already exists"}, status=400)
        
        user = User.objects.create_user(
            username=username, 
            password=password, 
            email=email,
            first_name=first_name,
            last_name=last_name
        )
        
        # If user is a service provider, create provider profile
        if user_type == "provider":
            provider_data = data.get("provider_data", {})
            ServiceProvider.objects.create(
                user=user,
                service_type=provider_data.get("service_type"),
                specialization=provider_data.get("specialization", ""),
                experience=provider_data.get("experience", 0),
                hourly_rate=provider_data.get("hourly_rate", 0),
                locations=provider_data.get("locations", []),
                description=provider_data.get("description", "")
            )
        
        return JsonResponse({"message": "User registered successfully"})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

@csrf_exempt
@require_http_methods(["POST"])
def login_user(request):
    try:
        data = json.loads(request.body)
        username = data.get("username")
        password = data.get("password")
        
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            
            # Check if user is admin, provider, or regular customer
            user_type = "customer"
            if user.is_superuser:
                user_type = "admin"
            elif hasattr(user, 'serviceprovider'):
                user_type = "provider"
            
            return JsonResponse({
                "message": "Login successful",
                "user_type": user_type,
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name
            })
        return JsonResponse({"error": "Invalid credentials"}, status=400)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

@csrf_exempt
@require_http_methods(["POST"])
def book_service(request):
    try:
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Login required"}, status=403)
        
        data = json.loads(request.body)
        booking = Booking.objects.create(
            customer=request.user,
            service_id=data.get("service_id"),
            provider_id=data.get("provider_id"),
            date_time=data.get("date_time"),
            address=data.get("address"),
            special_requests=data.get("special_requests", ""),
            status='pending'
        )
        return JsonResponse({
            "message": "Booking created successfully", 
            "booking_id": booking.id
        })
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

@csrf_exempt
@require_http_methods(["GET"])
def get_services(request):
    try:
        service_type = request.GET.get('type', 'all')
        
        if service_type == 'all':
            services = Service.objects.filter(is_active=True)
        else:
            services = Service.objects.filter(service_type=service_type, is_active=True)
        
        services_data = []
        for service in services:
            services_data.append({
                'id': service.id,
                'name': service.name,
                'description': service.description,
                'price': str(service.price),
                'duration': service.duration,
                'type': service.service_type
            })
        
        return JsonResponse({"services": services_data})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

@csrf_exempt
@require_http_methods(["GET"])
def get_providers(request):
    try:
        service_type = request.GET.get('service_type')
        location = request.GET.get('location')
        
        providers = ServiceProvider.objects.filter(is_verified=True)
        
        if service_type:
            providers = providers.filter(service_type=service_type)
        
        providers_data = []
        for provider in providers:
            # Check if provider serves the requested location
            if location and location not in provider.locations:
                continue
                
            # Calculate average rating
            reviews = Review.objects.filter(provider=provider)
            avg_rating = sum([r.rating for r in reviews]) / len(reviews) if reviews else 0
            
            providers_data.append({
                'id': provider.id,
                'name': f"{provider.user.first_name} {provider.user.last_name}",
                'experience': provider.experience,
                'rating': round(avg_rating, 1),
                'service_type': provider.service_type,
                'specialization': provider.specialization,
                'hourly_rate': str(provider.hourly_rate),
                'locations': provider.locations,
                'description': provider.description
            })
        
        return JsonResponse({"providers": providers_data})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

@csrf_exempt
@require_http_methods(["GET"])
def get_user_bookings(request):
    try:
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Login required"}, status=403)
        
        bookings = Booking.objects.filter(customer=request.user).order_by('-created_at')
        
        bookings_data = []
        for booking in bookings:
            # Check if review exists for this booking
            has_review = Review.objects.filter(booking=booking).exists()
            
            bookings_data.append({
                'id': booking.id,
                'service_name': booking.service.name,
                'provider_name': f"{booking.provider.user.first_name} {booking.provider.user.last_name}",
                'date_time': booking.date_time.isoformat(),
                'address': booking.address,
                'status': booking.status,
                'can_review': booking.status == 'completed' and not has_review,
                'has_review': has_review
            })
        
        return JsonResponse({"bookings": bookings_data})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

@csrf_exempt
@require_http_methods(["POST"])
def submit_review(request):
    try:
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Login required"}, status=403)
        
        data = json.loads(request.body)
        booking_id = data.get("booking_id")
        rating = data.get("rating")
        comment = data.get("comment", "")
        
        booking = Booking.objects.get(id=booking_id, customer=request.user)
        
        # Check if booking is completed and review doesn't exist
        if booking.status != 'completed':
            return JsonResponse({"error": "Can only review completed bookings"}, status=400)
        
        if Review.objects.filter(booking=booking).exists():
            return JsonResponse({"error": "Review already submitted for this booking"}, status=400)
        
        review = Review.objects.create(
            booking=booking,
            customer=request.user,
            provider=booking.provider,
            rating=rating,
            comment=comment
        )
        
        return JsonResponse({"message": "Review submitted successfully"})
    except Booking.DoesNotExist:
        return JsonResponse({"error": "Booking not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

@csrf_exempt
@require_http_methods(["POST"])
def update_booking_status(request):
    try:
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Login required"}, status=403)
        
        data = json.loads(request.body)
        booking_id = data.get("booking_id")
        status = data.get("status")
        
        # Check if user has permission to update this booking
        if request.user.is_superuser:
            booking = Booking.objects.get(id=booking_id)
        elif hasattr(request.user, 'serviceprovider'):
            booking = Booking.objects.get(id=booking_id, provider__user=request.user)
        else:
            booking = Booking.objects.get(id=booking_id, customer=request.user)
        
        booking.status = status
        booking.save()
        
        return JsonResponse({"message": "Booking status updated successfully"})
    except Booking.DoesNotExist:
        return JsonResponse({"error": "Booking not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

@csrf_exempt
@require_http_methods(["GET"])
def get_provider_dashboard(request):
    try:
        if not request.user.is_authenticated or not hasattr(request.user, 'serviceprovider'):
            return JsonResponse({"error": "Provider access required"}, status=403)
        
        provider = request.user.serviceprovider
        bookings = Booking.objects.filter(provider=provider)
        
        dashboard_data = {
            'total_jobs': bookings.count(),
            'completed_jobs': bookings.filter(status='completed').count(),
            'upcoming_jobs': bookings.filter(status__in=['confirmed', 'pending']).count(),
            'provider_info': {
                'service_type': provider.service_type,
                'specialization': provider.specialization,
                'experience': provider.experience,
                'hourly_rate': str(provider.hourly_rate),
                'locations': provider.locations,
                'description': provider.description
            },
            'appointments': []
        }
        
        # Get upcoming appointments
        upcoming_bookings = bookings.filter(status__in=['confirmed', 'pending']).order_by('date_time')
        for booking in upcoming_bookings:
            dashboard_data['appointments'].append({
                'id': booking.id,
                'service_name': booking.service.name,
                'customer_name': f"{booking.customer.first_name} {booking.customer.last_name}",
                'date_time': booking.date_time.isoformat(),
                'status': booking.status
            })
        
        return JsonResponse(dashboard_data)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

def logout_user(request):
    logout(request)
    return JsonResponse({"message": "Logged out successfully"})