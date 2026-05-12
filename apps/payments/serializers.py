from rest_framework import serializers
from .models import SubscriptionPlan, UserSubscription, Payment



class SubscriptionPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubscriptionPlan
        fields = [
            'id',
            'name',
            'price',
            'max_courses',
            'description',
            'is_active'
        ]



class UserSubscriptionSerializer(serializers.ModelSerializer):
    plan_name = serializers.CharField(
        source='plan.name',
        read_only=True
    )
    plan_price = serializers.DecimalField(
        source='plan.price',
        max_digits=8,
        decimal_places=2,
        read_only=True
    )
    max_courses = serializers.IntegerField(
        source='plan.max_courses',
        read_only=True
    )
    class Meta:
        model = UserSubscription
        fields = [
            'id',
            'plan_name',
            'plan_price',
            'max_courses',
            'status',
            'started_at',
            'expires_at',
            'is_active'
        ]



class PaymentSerializer(serializers.ModelSerializer):
    plan_name = serializers.CharField(
        source='plan.name',
        read_only=True
    )
    class Meta:
        model = Payment
        fields = [
            'id',
            'plan_name',
            'amount',
            'currency',
            'status',
            'stripe_payment_intent_id',
            'created_at'
        ]
        
        
        