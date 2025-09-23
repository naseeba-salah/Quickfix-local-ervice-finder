# QuickFix - Local Service Finder

A Django-based web application for connecting customers with local service providers.

## Features

### User Management
- **Custom User Model** with role-based access (Customer, Provider, Admin)
- **Registration and Authentication** with secure login/logout
- **Role-based Dashboards** for different user types

### Service Management
- **Service Listings** with detailed descriptions and pricing
- **Search and Filter** functionality by service type and location
- **Service Provider Profiles** with verification status
- **Rating and Review System** for completed services

### Booking System
- **Service Booking** with date scheduling
- **Booking Management** with status tracking (Pending, Confirmed, Completed, Cancelled)
- **Real-time Status Updates** for service providers
- **Booking History** for customers and providers

### Admin Panel
- **Comprehensive Admin Interface** for managing all entities
- **User Management** with role assignments
- **Service Verification** and approval workflow
- **Booking and Review Monitoring**

## Technology Stack

- **Backend**: Django 5.2.6
- **Database**: SQLite (Development)
- **Frontend**: Bootstrap 5.3.0 with custom CSS
- **Icons**: Bootstrap Icons
- **Authentication**: Django's built-in authentication system

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Quickfix-local-service-finder
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # source venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install django
   ```

4. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run development server**
   ```bash
   python manage.py runserver
   ```

## Usage

### For Customers
1. **Register** with role "Customer"
2. **Browse Services** or use search functionality
3. **Book Services** by selecting date and time
4. **Track Bookings** in customer dashboard
5. **Leave Reviews** after service completion

### For Service Providers
1. **Register** with role "Service Provider"
2. **Create Services** with descriptions and pricing
3. **Manage Bookings** and update status
4. **View Customer Information** and booking history
5. **Build Reputation** through customer reviews

### For Administrators
1. **Access Admin Panel** at `/admin/`
2. **Manage Users** and verify service providers
3. **Monitor Bookings** and resolve issues
4. **Moderate Reviews** and maintain quality
5. **Generate Reports** and analytics

## Project Structure

```
Quickfix-local-service-finder/
├── base/                    # Main Django app
│   ├── models.py           # Database models
│   ├── views.py            # View controllers
│   ├── forms.py            # Django forms
│   ├── urls.py             # URL patterns
│   └── admin.py            # Admin configuration
├── qkfix/                  # Django project settings
├── templates/              # HTML templates
│   ├── base.html          # Base template
│   ├── home.html          # Homepage
│   ├── login.html         # Login page
│   ├── register.html      # Registration page
│   └── services/          # Service-related templates
├── static/                 # Static files (CSS, JS, images)
├── venv/                   # Virtual environment
└── manage.py              # Django management script
```

## Models

### User
Custom user model extending AbstractUser with additional fields:
- `role`: Customer, Provider, or Admin
- `phone`: Contact number
- `location`: Geographic location

### ServiceProvider
Provider profile linked to User:
- `verified`: Admin verification status
- `bio`: Provider description

### Service
Service offerings:
- `title`: Service name
- `description`: Detailed description
- `price`: Service pricing
- `available`: Service availability status

### Booking
Service bookings:
- `customer`: Linked to User (Customer)
- `service`: Linked to Service
- `scheduled_date`: Appointment date/time
- `status`: Booking status (Pending, Confirmed, Completed, Cancelled)

### Review
Service reviews:
- `booking`: One-to-one with Booking
- `rating`: 1-5 star rating
- `comment`: Review text

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contact

For questions or support, please contact: support@quickfix.com

## Version History

- **v1.0.0** - Initial release with core functionality
  - User registration and authentication
  - Service listings and search
  - Booking system
  - Review and rating system
  - Admin interface