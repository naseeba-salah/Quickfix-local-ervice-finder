from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from base.models import ServiceProvider, Service, Booking, Review
from django.utils import timezone
from datetime import timedelta
import random

User = get_user_model()

class Command(BaseCommand):
    help = 'Create sample data for testing the QuickFix application'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Creating sample data...'))

        # Create sample users
        # Customer users
        customers = []
        for i in range(1, 4):
            customer, created = User.objects.get_or_create(
                username=f'customer{i}',
                defaults={
                    'email': f'customer{i}@example.com',
                    'first_name': f'Customer',
                    'last_name': f'User{i}',
                    'role': 'customer',
                    'phone': f'555-010{i}',
                    'location': ['New York', 'Los Angeles', 'Chicago'][i-1]
                }
            )
            if created:
                customer.set_password('testpass123')
                customer.save()
            customers.append(customer)
            
        # Provider users
        providers = []
        provider_data = [
            {
                'username': 'plumber_joe',
                'email': 'joe@plumbing.com',
                'first_name': 'Joe',
                'last_name': 'Smith',
                'location': 'New York',
                'phone': '555-0201',
                'bio': 'Professional plumber with 10 years of experience. Licensed and insured.'
            },
            {
                'username': 'cleaner_mary',
                'email': 'mary@cleaning.com',
                'first_name': 'Mary',
                'last_name': 'Johnson',
                'location': 'Los Angeles',
                'phone': '555-0202',
                'bio': 'Eco-friendly house cleaning service. We use only green products.'
            },
            {
                'username': 'handyman_bob',
                'email': 'bob@handyman.com',
                'first_name': 'Bob',
                'last_name': 'Wilson',
                'location': 'Chicago',
                'phone': '555-0203',
                'bio': 'General handyman services. No job too small!'
            }
        ]
        
        for data in provider_data:
            user, created = User.objects.get_or_create(
                username=data['username'],
                defaults={
                    'email': data['email'],
                    'first_name': data['first_name'],
                    'last_name': data['last_name'],
                    'role': 'provider',
                    'phone': data['phone'],
                    'location': data['location']
                }
            )
            if created:
                user.set_password('testpass123')
                user.save()
                
            # Create service provider profile
            provider, created = ServiceProvider.objects.get_or_create(
                user=user,
                defaults={
                    'verified': True,
                    'bio': data['bio']
                }
            )
            providers.append(provider)

        # Create sample services
        services_data = [
            # Plumber Joe's services
            {
                'provider': providers[0],
                'title': 'Emergency Plumbing Repair',
                'description': 'Quick and reliable plumbing repairs for leaks, clogs, and broken pipes. Available 24/7 for emergencies.',
                'price': 89.99
            },
            {
                'provider': providers[0],
                'title': 'Kitchen Faucet Installation',
                'description': 'Professional installation of kitchen faucets. Includes removal of old faucet and proper installation.',
                'price': 129.99
            },
            # Cleaner Mary's services
            {
                'provider': providers[1],
                'title': 'Deep House Cleaning',
                'description': 'Comprehensive deep cleaning service for your entire home. Includes all rooms, bathrooms, and kitchen.',
                'price': 199.99
            },
            {
                'provider': providers[1],
                'title': 'Regular Weekly Cleaning',
                'description': 'Weekly maintenance cleaning to keep your home spotless. Recurring service with discount.',
                'price': 79.99
            },
            # Handyman Bob's services
            {
                'provider': providers[2],
                'title': 'Furniture Assembly',
                'description': 'Professional assembly of furniture from IKEA, Walmart, Amazon and other retailers.',
                'price': 59.99
            },
            {
                'provider': providers[2],
                'title': 'TV Wall Mounting',
                'description': 'Safe and secure TV mounting service. Includes finding studs and cable management.',
                'price': 99.99
            }
        ]

        services = []
        for service_data in services_data:
            service, created = Service.objects.get_or_create(
                provider=service_data['provider'],
                title=service_data['title'],
                defaults=service_data
            )
            services.append(service)

        # Create sample bookings
        booking_statuses = ['pending', 'confirmed', 'completed', 'cancelled']
        
        for i in range(8):
            customer = random.choice(customers)
            service = random.choice(services)
            
            # Create booking with random future/past date based on status
            status = random.choice(booking_statuses)
            if status in ['completed', 'cancelled']:
                # Past date for completed/cancelled bookings
                scheduled_date = timezone.now() - timedelta(days=random.randint(1, 30))
            else:
                # Future date for pending/confirmed bookings
                scheduled_date = timezone.now() + timedelta(days=random.randint(1, 30))
            
            booking, created = Booking.objects.get_or_create(
                customer=customer,
                service=service,
                scheduled_date=scheduled_date,
                defaults={'status': status}
            )
            
            # Create reviews for completed bookings
            if status == 'completed' and created:
                Review.objects.create(
                    booking=booking,
                    rating=random.randint(3, 5),
                    comment=random.choice([
                        'Great service! Very professional and on time.',
                        'Excellent work quality. Would definitely book again.',
                        'Good service, reasonably priced.',
                        'Very satisfied with the results. Highly recommend!',
                        'Professional and efficient. Great communication.'
                    ])
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created sample data:\n'
                f'- {len(customers)} customers\n'
                f'- {len(providers)} service providers\n'
                f'- {len(services)} services\n'
                f'- Sample bookings and reviews'
            )
        )
        
        self.stdout.write(
            self.style.SUCCESS(
                '\nSample login credentials:\n'
                'Customers: customer1, customer2, customer3 (password: testpass123)\n'
                'Providers: plumber_joe, cleaner_mary, handyman_bob (password: testpass123)\n'
                'Admin: admin (existing admin user)'
            )
        )