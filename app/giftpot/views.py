import stripe
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.db import models
from django.db.models import Sum
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from drf_yasg.utils import swagger_auto_schema
from rest_framework import permissions, status
from rest_framework.generics import CreateAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from app.giftpot.models import GiftPotContributedList, GiftPotModel
from app.giftpot.serializers import GiftPotCreateSerializer

# Set the stripe API key
stripe.api_key = settings.STRIPE_SECRET_KEY

# User model
User = get_user_model()

# **Views**

# 1. User Signup and Stripe Email Linking
class AddStripeEmail(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        user = request.user
        profile = user.profile
        stripe_email = request.data.get("stripe_email")

        if not stripe_email:
            return Response({
                "error": "Stripe email is required."
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Fetch Stripe Account via email
            accounts = stripe.Account.list(limit=3)
            account = None
            for acc in accounts.data:
                if acc.email == stripe_email:
                    account = acc
                    break

            if account is None:
                return Response({
                    "error": "No Stripe account found with that email."
                }, status=status.HTTP_404_NOT_FOUND)

            profile.stripe_account_id = account.id
            profile.save()

            return Response({
                "message": "Stripe account linked successfully.",
                "stripe_account_id": account.id
            })

        except stripe.error.StripeError as e:
            return Response({
                "error": "Failed to retrieve Stripe account",
                "message": str(e.user_message or str(e))
            }, status=status.HTTP_400_BAD_REQUEST)


# 3. Create Gift Pot
class CreateGiftPotView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @swagger_auto_schema(
        operation_summary="Create New Gift Pot",
        operation_description="For collecting amounts for purchasing a gift",
        request_body=GiftPotCreateSerializer,
    )
    def post(self, request, *args, **kwargs):
        # profile = request.user.profile

        # # Ensure Stripe account is linked
        # if not profile.stripe_account_id:
        #     return Response({
        #         "error": "You must link your Stripe account before creating a Gift Pot."
        #     }, status=status.HTTP_400_BAD_REQUEST)

        serializer = GiftPotCreateSerializer(data=request.data)
        if serializer.is_valid():
            gift_pot = serializer.save(creator=request.user, creator_stripe_account=4242424242424242)
            return Response({
                "success": "Gift Pot Created Successfully",
                "gift_pot_id": gift_pot.gift_id
            }, status=status.HTTP_201_CREATED)

        return Response({
            "error": "Invalid data",
            "details": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


# 4. Contribute to Gift Pot
class GiftPotContributeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, gift_pot_id):
        gift_pot = get_object_or_404(GiftPotModel, gift_id=gift_pot_id)
        contributed_amount = request.data.get("contributed_amount")

        if not contributed_amount:
            return Response({
                "error": "Contributed amount is required."
            }, status=status.HTTP_400_BAD_REQUEST)

        # Ensure the user is not contributing to their own gift pot
        if gift_pot.creator == request.user:
            return Response({
                "error": "You cannot contribute to your own gift pot."
            }, status=status.HTTP_400_BAD_REQUEST)

        creator_profile = gift_pot.creator.profile
        stripe_account_id = creator_profile.stripe_account_id

        if not stripe_account_id:
            return Response({
                "error": "Gift pot creator does not have a linked Stripe account."
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Create Stripe checkout session
            checkout_session = stripe.checkout.Session.create(
                payment_method_types=["card"],
                line_items=[{
                    "price_data": {
                        "currency": "usd",
                        "unit_amount": int(contributed_amount * 100),
                        "product_data": {
                            "name": f"Contribution to GiftPot: {gift_pot.product_name}",
                        },
                    },
                    "quantity": 1,
                }],
                mode="payment",
                success_url=f"http://yourwebsite.com/api/v1/success/{gift_pot.gift_id}/",
                cancel_url="http://yourwebsite.com/api/v1/cancel/",
                payment_intent_data={
                    "application_fee_amount": int(contributed_amount * 0.09 * 100),
                    "transfer_data": {
                        "destination": stripe_account_id,
                    },
                    "metadata": {
                        "gift_pot_id": str(gift_pot.gift_id),
                        "contributor_id": str(request.user.id),
                    }
                }
            )

            return Response({"checkout_url": checkout_session.url})

        except stripe.error.StripeError as e:
            return Response({
                "error": "Stripe error",
                "message": str(e.user_message or str(e))
            }, status=status.HTTP_400_BAD_REQUEST)


# 5. Webhook for Stripe Payment Confirmation
@method_decorator(csrf_exempt, name='dispatch')
class StripeWebhookView(APIView):
    permission_classes = []

    def post(self, request, *args, **kwargs):
        payload = request.body
        sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
            )
        except (ValueError, stripe.error.SignatureVerificationError):
            return Response(status=400)

        if event['type'] == 'checkout.session.completed':
            session = event['data']['object']
            gift_pot_id = session['metadata']['gift_pot_id']
            contributor_id = session['metadata']['contributor_id']
            amount_total = session['amount_total'] / 100  # Convert to USD

            try:
                gift_pot = GiftPotModel.objects.get(gift_id=gift_pot_id)
                contributor = User.objects.get(id=contributor_id)

                # Save the transaction
                GiftPotContributedList.objects.create(
                    gift_pot=gift_pot,
                    contributor=contributor,
                    contributed_amount=amount_total
                )

                gift_pot.update_total_contribution()

                # Send confirmation emails
                self.send_contribution_emails(gift_pot, contributor, amount_total)

            except Exception as e:
                return Response({"error": str(e)}, status=500)

        return Response(status=200)

    def send_contribution_emails(self, gift_pot, contributor, amount):
        subject = f"🎁 Thank you for contributing to '{gift_pot.product_name}'!"
        message = (
            f"Hi {contributor.username},\n\n"
            f"You've successfully contributed ${amount:.2f} to the gift pot: {gift_pot.product_name}.\n"
            f"Your support means a lot!\n\n"
            f"- Team GiftPot"
        )

        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [contributor.email])

        if gift_pot.creator.email:
            creator_msg = (
                f"Hi {gift_pot.creator.username},\n\n"
                f"{contributor.username} has just contributed ${amount:.2f} to your gift pot '{gift_pot.product_name}'.\n"
                f"Check your pot to see the progress!"
            )
            send_mail(
                "💰 New contribution to your gift pot",
                creator_msg,
                settings.DEFAULT_FROM_EMAIL,
                [gift_pot.creator.email]
            )



class GiftPotListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @swagger_auto_schema(
        operation_summary="View Gift Pots",
        operation_description="View a list of all gift pots or search for a specific gift pot by its ID.",
    )
    def get(self, request):
        gift_pot_id = request.query_params.get('gift_pot_id', None)  # Search by gift_pot_id
        
        if gift_pot_id:
            # Search for a specific gift pot
            gift_pot = get_object_or_404(GiftPotModel, gift_id=gift_pot_id)
            progress = (gift_pot.total_contributed_amount / gift_pot.amount) * 100 if gift_pot.amount > 0 else 0
            return Response({
                "gift_pot_id": gift_pot.gift_id,
                "product_name": gift_pot.product_name,
                "product_image": gift_pot.product_image,
                "total_amount": gift_pot.amount,
                "contributed_amount": gift_pot.total_contributed_amount,
                "progress_percent": progress,
                "is_creator": gift_pot.creator == request.user  # Show if the user is the creator
            })

        # If no search, show all gift pots
        gift_pots = GiftPotModel.objects.all()
        gift_pot_list = []
        for gift_pot in gift_pots:
            progress = (gift_pot.total_contributed_amount / gift_pot.amount) * 100 if gift_pot.amount > 0 else 0
            gift_pot_list.append({
                "gift_pot_id": gift_pot.gift_id,
                "product_name": gift_pot.product_name,
                "product_image": gift_pot.product_image,
                "total_amount": gift_pot.amount,
                "contributed_amount": gift_pot.total_contributed_amount,
                "progress_percent": progress,
                "is_creator": gift_pot.creator == request.user  # Show if the user is the creator
            })

        return Response(gift_pot_list)