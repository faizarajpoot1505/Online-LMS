import stripe
from django.conf import settings

stripe.api_key = settings.STRIPE_SECRET_KEY

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json
from .models import SubscriptionPlan, UserSubscription, Payment
from .serializers import (
    SubscriptionPlanSerializer,
    UserSubscriptionSerializer,
    PaymentSerializer
)



class PlanListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        plans = SubscriptionPlan.objects.filter(is_active=True)
        serializer = SubscriptionPlanSerializer(plans, many=True)
        return Response(serializer.data)




class MySubscriptionView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            subscription = UserSubscription.objects.get(user=request.user)
            serializer = UserSubscriptionSerializer(subscription)
            return Response(serializer.data)
        except UserSubscription.DoesNotExist:
            return Response({
                "message": "Koi subscription nahi hai",
                "plan": "free"
            })




class CreateCheckoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        plan_id = request.data.get('plan_id')

        try:
            plan = SubscriptionPlan.objects.get(
                pk=plan_id,
                is_active=True
            )
        except SubscriptionPlan.DoesNotExist:
            return Response(
                {"error": "Plan nahi mila!"},
                status=status.HTTP_404_NOT_FOUND
            )

        if plan.name == 'free':
            self._activate_free_plan(request.user, plan)
            return Response({
                "message": "Free plan activate ho gaya!",
                "plan": plan.name
            })
        if not plan.stripe_price_id:
            return Response(
                {"error": "Is plan ka Stripe price configure nahi hai!"},
                status=status.HTTP_400_BAD_REQUEST
            )
        if not settings.STRIPE_SECRET_KEY:
            return Response(
                {"error": "Stripe key set nahi hai settings mein!"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        try:
            checkout_session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[{
                    'price': plan.stripe_price_id,
                    'quantity': 1,
                }],
                mode='subscription',
                success_url='http://localhost:8000/api/payments/success/',
                cancel_url='http://localhost:8000/api/payments/cancel/',
                metadata={
                    'user_id': request.user.id,
                    'plan_id': plan.id
                }
            )
            Payment.objects.create(
                user=request.user,
                plan=plan,
                amount=plan.price,
                status=Payment.PENDING,
                stripe_payment_intent_id=checkout_session.id
            )
            return Response({
                "checkout_url": checkout_session.url,
                "session_id": checkout_session.id,
                "message": "Is URL pe jao payment ke liye!"
            })
        except stripe.error.AuthenticationError:
            return Response(
                {"error": "Stripe Secret Key galat hai! Settings check karo."},
                status=status.HTTP_400_BAD_REQUEST
            )
        except stripe.error.StripeError as e:
            return Response(
                {"error": f"Stripe Error: {str(e)}"},
                status=status.HTTP_400_BAD_REQUEST
            )

    def _activate_free_plan(self, user, plan):
        UserSubscription.objects.update_or_create(
            user=user,
            defaults={
                'plan': plan,
                'status': UserSubscription.ACTIVE,
            }
        )




@method_decorator(csrf_exempt, name='dispatch')
class StripeWebhookView(APIView):
    permission_classes = []

    def post(self, request):
        payload = request.body
        sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
        webhook_secret = settings.STRIPE_WEBHOOK_SECRET

        try:
            if webhook_secret:
                event = stripe.Webhook.construct_event(
                    payload, sig_header, webhook_secret
                )
            else:
                data = json.loads(payload)
                event = data
        except Exception as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        event_type = event.get('type', '')
        data_object = event.get('data', {}).get('object', {})
        if event_type == 'checkout.session.completed':
            self._handle_payment_success(data_object)
        elif event_type == 'customer.subscription.deleted':
            self._handle_subscription_cancelled(data_object)

        return Response({"status": "ok"})

    def _handle_payment_success(self, session):
        try:
            user_id = session.get('metadata', {}).get('user_id')
            plan_id = session.get('metadata', {}).get('plan_id')

            if not user_id or not plan_id:
                return

            from apps.users.models import User
            user = User.objects.get(pk=user_id)
            plan = SubscriptionPlan.objects.get(pk=plan_id)

            UserSubscription.objects.update_or_create(
                user=user,
                defaults={
                    'plan': plan,
                    'status': UserSubscription.ACTIVE,
                    'stripe_customer_id': session.get('customer'),
                    'stripe_subscription_id': session.get('subscription'),
                    'expires_at': timezone.now() + timezone.timedelta(days=30)
                }
            )
            Payment.objects.filter(
                stripe_payment_intent_id=session.get('id')
            ).update(status=Payment.SUCCESS)
        except Exception as e:
            print(f"Webhook error: {e}")


    def _handle_subscription_cancelled(self, subscription):
        try:
            stripe_sub_id = subscription.get('id')
            UserSubscription.objects.filter(
                stripe_subscription_id=stripe_sub_id
            ).update(status=UserSubscription.CANCELLED)
        except Exception as e:
            print(f"Cancel webhook error: {e}")




class PaymentHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        payments = Payment.objects.filter(
            user=request.user
        ).order_by('-created_at')
        serializer = PaymentSerializer(payments, many=True)
        return Response({
            "total_payments": payments.count(),
            "payments": serializer.data
        })




class CancelSubscriptionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            subscription = UserSubscription.objects.get(
                user=request.user,
                status=UserSubscription.ACTIVE
            )
        except UserSubscription.DoesNotExist:
            return Response(
                {"error": "Active subscription nahi hai!"},
                status=status.HTTP_404_NOT_FOUND
            )
        if subscription.stripe_subscription_id:
            try:
                stripe.Subscription.delete(
                    subscription.stripe_subscription_id
                )
            except stripe.error.StripeError as e:
                return Response(
                    {"error": f"Stripe Error: {str(e)}"},
                    status=status.HTTP_400_BAD_REQUEST
                )
        subscription.status = UserSubscription.CANCELLED
        subscription.save()

        return Response({
            "message": "Subscription cancel ho gayi!",
            "status": "cancelled"
        })




class PaymentSuccessView(APIView):
    permission_classes = []

    def get(self, request):
        return Response({
            "message": "Payment successful! Subscription activate ho gayi!"
        })



class PaymentCancelView(APIView):
    permission_classes = []

    def get(self, request):
        return Response({
            "message": "Payment cancel ho gayi!"
        })
        
        
        