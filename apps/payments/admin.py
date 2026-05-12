from django.contrib import admin
from .models import SubscriptionPlan, UserSubscription, Payment

# Register your models here.
@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ['name','price','max_courses','is_active']
    
    
@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ['user','plan','status','started_at','expires_at']
    
    

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['user','plan','amount','status','created_at']
    list_filter = ['status']
    
    
    