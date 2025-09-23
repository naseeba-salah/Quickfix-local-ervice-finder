from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views import View
from django.views.generic import ListView
from django.db.models import Q, Avg
from .forms import SignUpForm, ServiceForm, BookingForm, ReviewForm
from .models import Service, ServiceProvider, Booking, Review, User
from django.utils.decorators import method_decorator
from django.http import JsonResponse, Http404
from django.core.exceptions import ValidationError, PermissionDenied
from django.utils import timezone
import json

class RegistrationView(View):
    def get(self, request):
        form = SignUpForm()
        return render(request, "register.html", {"form": form})

    def post(self, request):
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()  # saves user with hashed password
            login(request, user)  # auto-login
            messages.success(request, f'Welcome to QuickFix, {user.username}!')
            return redirect("home")
        return render(request, "register.html", {"form": form})

class LoginView(View):
    def get(self, request):
        return render(request, "login.html", {"error": None})

    def post(self, request):
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect("home")
        else:
            error = "Login failed: Invalid username or password."
            return render(request, "login.html", {"error": error})

def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect("login")

def home(request):
    # Get some featured services for the homepage
    featured_services = Service.objects.filter(available=True).select_related('provider__user')[:6]
    return render(request, "home.html", {
        'featured_services': featured_services
    })

# Service Views
class ServiceListView(ListView):
    model = Service
    template_name = 'services/list.html'
    context_object_name = 'services'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = Service.objects.filter(available=True).select_related('provider__user')
        
        # Search functionality
        search_query = self.request.GET.get('search')
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) | 
                Q(description__icontains=search_query)
            )
        
        # Location filter
        location = self.request.GET.get('location')
        if location:
            queryset = queryset.filter(provider__user__location__icontains=location)
        
        return queryset.annotate(avg_rating=Avg('booking__review__rating'))
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        context['location_filter'] = self.request.GET.get('location', '')
        return context

def service_detail(request, service_id):
    service = get_object_or_404(Service, id=service_id, available=True)
    reviews = Review.objects.filter(booking__service=service).select_related('booking__customer')
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
    
    context = {
        'service': service,
        'reviews': reviews,
        'avg_rating': round(avg_rating, 1),
        'total_reviews': reviews.count()
    }
    return render(request, 'services/detail.html', context)

@login_required
def book_service(request, service_id):
    service = get_object_or_404(Service, id=service_id, available=True)
    
    # Check if user is a customer
    if request.user.role != 'customer':
        messages.error(request, 'Only customers can book services.')
        return redirect('service_detail', service_id=service.id)
    
    if request.method == 'POST':
        try:
            scheduled_date_str = request.POST.get('scheduled_date')
            if not scheduled_date_str:
                messages.error(request, 'Please select a date and time for your booking.')
                return render(request, 'services/book.html', {'service': service})
            
            from datetime import datetime
            scheduled_date = datetime.fromisoformat(scheduled_date_str.replace('T', ' '))
            
            # Check if the scheduled date is in the future
            if scheduled_date <= timezone.now():
                messages.error(request, 'Please select a future date and time.')
                return render(request, 'services/book.html', {'service': service})
            
            booking = Booking.objects.create(
                customer=request.user,
                service=service,
                scheduled_date=scheduled_date
            )
            messages.success(request, f'Your booking for "{service.title}" has been created successfully!')
            return redirect('booking_detail', booking_id=booking.id)
            
        except ValueError:
            messages.error(request, 'Invalid date format. Please select a valid date and time.')
        except Exception as e:
            messages.error(request, 'An error occurred while creating your booking. Please try again.')
    
    return render(request, 'services/book.html', {
        'service': service,
        'today': timezone.now().date(),
        'now': timezone.now().time()
    })

# Dashboard Views
@login_required
def customer_dashboard(request):
    if request.user.role != 'customer':
        messages.error(request, 'Access denied. Customer dashboard only.')
        return redirect('home')
    
    bookings = Booking.objects.filter(customer=request.user).select_related('service__provider__user').order_by('-created_at')
    return render(request, 'dashboard/customer.html', {'bookings': bookings})

@login_required
def provider_dashboard(request):
    if request.user.role != 'provider':
        messages.error(request, 'Access denied. Service provider dashboard only.')
        return redirect('home')
    
    # Get or create service provider profile
    provider, created = ServiceProvider.objects.get_or_create(user=request.user)
    
    # Handle service creation
    if request.method == 'POST':
        try:
            title = request.POST.get('title', '').strip()
            description = request.POST.get('description', '').strip()
            price = request.POST.get('price', '').strip()
            
            if not all([title, description, price]):
                messages.error(request, 'Please fill in all required fields.')
            else:
                try:
                    price_decimal = float(price)
                    if price_decimal < 0:
                        messages.error(request, 'Price must be a positive number.')
                    else:
                        Service.objects.create(
                            provider=provider,
                            title=title,
                            description=description,
                            price=price_decimal
                        )
                        messages.success(request, f'Service "{title}" has been created successfully!')
                except ValueError:
                    messages.error(request, 'Please enter a valid price.')
        except Exception as e:
            messages.error(request, 'An error occurred while creating the service. Please try again.')
        
        return redirect('provider_dashboard')
    
    services = Service.objects.filter(provider=provider)
    bookings = Booking.objects.filter(service__provider=provider).select_related('customer', 'service').order_by('-created_at')
    
    return render(request, 'dashboard/provider.html', {
        'provider': provider,
        'services': services,
        'bookings': bookings
    })

@login_required
def booking_detail(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    
    # Check if user has access to this booking
    if request.user != booking.customer and request.user != booking.service.provider.user:
        messages.error(request, 'You do not have permission to view this booking.')
        return redirect('home')
    
    return render(request, 'bookings/detail.html', {'booking': booking})

@login_required
def update_booking_status(request, booking_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request method'}, status=405)
    
    booking = get_object_or_404(Booking, id=booking_id)
    
    # Only service provider can update booking status
    if request.user != booking.service.provider.user:
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    try:
        data = json.loads(request.body)
        new_status = data.get('status')
        
        if new_status in [choice[0] for choice in Booking.STATUS_CHOICES]:
            booking.status = new_status
            booking.save()
            return JsonResponse({'success': True, 'status': booking.get_status_display()})
        else:
            return JsonResponse({'error': 'Invalid status'}, status=400)
    
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON data'}, status=400)

@login_required
def add_review(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, customer=request.user, status='completed')
    
    # Check if review already exists
    if hasattr(booking, 'review'):
        messages.info(request, 'You have already reviewed this service.')
        return redirect('booking_detail', booking_id=booking.id)
    
    if request.method == 'POST':
        rating = request.POST.get('rating')
        comment = request.POST.get('comment', '')
        
        if rating and 1 <= int(rating) <= 5:
            Review.objects.create(
                booking=booking,
                rating=int(rating),
                comment=comment
            )
            messages.success(request, 'Your review has been added successfully!')
            return redirect('booking_detail', booking_id=booking.id)
        else:
            messages.error(request, 'Please provide a valid rating (1-5 stars).')
    
    return render(request, 'reviews/add.html', {'booking': booking})
                                                                                                            