from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, ServiceProvider, Service, Booking, Review

class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ('username', 'email', 'role', 'phone', 'location', 'is_staff', 'is_active', 'date_joined')
    list_filter = ('role', 'is_staff', 'is_superuser', 'is_active', 'date_joined')
    fieldsets = (
        (None, {'fields': ('username', 'email', 'password', 'role', 'phone', 'location')}),
        ('Permissions', {'fields': ('is_staff', 'is_active', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'role', 'phone', 'location', 'password1', 'password2', 'is_staff', 'is_active')}
        ),
    )
    search_fields = ('username', 'email', 'phone')
    ordering = ('-date_joined',)

# Service Provider Admin
class ServiceProviderAdmin(admin.ModelAdmin):
    list_display = ('user', 'verified', 'bio_preview')
    list_filter = ('verified',)
    search_fields = ('user__username', 'user__email')
    list_editable = ('verified',)
    
    def bio_preview(self, obj):
        return obj.bio[:50] + '...' if len(obj.bio) > 50 else obj.bio
    bio_preview.short_description = 'Bio Preview'

# Service Admin
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'provider', 'price', 'available')
    list_filter = ('available', 'provider')
    search_fields = ('title', 'description', 'provider__user__username')
    list_editable = ('available', 'price')

# Booking Admin
class BookingAdmin(admin.ModelAdmin):
    list_display = ('customer', 'service', 'scheduled_date', 'status', 'created_at')
    list_filter = ('status', 'scheduled_date', 'created_at')
    search_fields = ('customer__username', 'service__title')
    list_editable = ('status',)
    date_hierarchy = 'scheduled_date'

# Review Admin
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('get_customer', 'get_service', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('booking__customer__username', 'booking__service__title', 'comment')
    readonly_fields = ('created_at',)
    
    def get_customer(self, obj):
        return obj.booking.customer.username
    get_customer.short_description = 'Customer'
    
    def get_service(self, obj):
        return obj.booking.service.title
    get_service.short_description = 'Service'

admin.site.register(User, CustomUserAdmin)
admin.site.register(ServiceProvider, ServiceProviderAdmin)
admin.site.register(Service, ServiceAdmin)
admin.site.register(Booking, BookingAdmin)
admin.site.register(Review, ReviewAdmin)

# Customize admin site headers
admin.site.site_header = "QuickFix Administration"
admin.site.site_title = "QuickFix Admin"
admin.site.index_title = "Welcome to QuickFix Administration"
