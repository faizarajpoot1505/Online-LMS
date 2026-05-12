from django.urls import path
from .views import (
    PlanListView,
    MySubscriptionView,
    CreateCheckoutView,
    StripeWebhookView,
    PaymentHistoryView,
    CancelSubscriptionView,
    PaymentSuccessView,
    PaymentCancelView
)


urlpatterns = [
    path('plans/',PlanListView.as_view(),name='plan-list'),
    path('my-subscription/',MySubscriptionView.as_view(),name='my-subscription'),
    path('checkout/',CreateCheckoutView.as_view(),name='checkout'),
    path('webhook/',StripeWebhookView.as_view(),name='stripe-webhook'),
    path('history/',PaymentHistoryView.as_view(),name='payment-history'),
    path('cancel/',CancelSubscriptionView.as_view(),name='cancel-subscription'),
    path('success/', PaymentSuccessView.as_view(), name='payment-success'),
    path('cancel/', PaymentCancelView.as_view(), name='payment-cancel'),
    
]