from django.db import models
from apps.users.models import User

# Create your models here.
class SubscriptionPlan(models.Model):
    FREE = 'free'
    BASIC = 'basic'
    PRO = 'pro'
    PLAN_CHOICES = [
        (FREE, 'Free'),
        (BASIC, 'Basic'),
        (PRO, 'Pro'),
    ]
    name = models.CharField(max_length=20,choices=PLAN_CHOICES, unique=True)
    price = models.DecimalField(max_digits=8,decimal_places=2,default=0.00)
    stripe_price_id = models.CharField(max_length=100, blank=True, null=True)
    max_courses = models.IntegerField(default=3)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.name} - Rs.{self.price}/month"
    
    
    
class UserSubscription(models.Model):
    ACTIVE = 'active'
    CANCELLED = 'cancelled'
    EXPIRED = 'expired'
    STATUS_CHOICES = [
        (ACTIVE, 'Active'),
        (CANCELLED, 'Cancelled'),
        (EXPIRED, 'Expired'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='subscription')
    plan = models.ForeignKey(SubscriptionPlan,on_delete=models.SET_NULL,null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=ACTIVE)
    stripe_subscription_id = models.CharField(max_length=100,blank=True,null=True)
    stripe_customer_id = models.CharField(max_length=100, blank=True,null=True)
    started_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.plan.name}"
    
    @property
    def is_active(self):
        return self.status == self.ACTIVE
    
    

class Payment(models.Model):
    SUCCESS = 'success'
    FAILED = 'failed'
    PENDING = 'pending'
    REFUNDED = 'refunded'
    STATUS_CHOICES = [
        (SUCCESS, 'Success'),
        (FAILED, 'Failed'),
        (PENDING, 'Pending'),
        (REFUNDED,'Refunded'),
    ]
    user = models.ForeignKey(User,on_delete=models.CASCADE,related_name='payments')
    plan = models.ForeignKey(SubscriptionPlan,on_delete=models.SET_NULL,null=True)
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    currency = models.CharField(max_length=10, default='pkr')
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default=PENDING)
    stripe_payment_intent_id = models.CharField(max_length=100,blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.amount} - {self.status}"
    
    
    