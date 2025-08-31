from django.core.cache import cache
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from app._ai.chatbot_3 import run
from app.chat.models import ChatMessage, ChatSession
from app.recommendation.shopify.fetchShopifyProducts import \
    fetch_all_shopify_products


# chatbot/utils/ai_engine.py
def call_ai_engine(session, message):
    # Based on all messages, generate next question or product result
    messages = session.messages.all().order_by('created_at')
    context = [{"role": m.sender, "content": m.message} for m in messages]  # noqa: F841

    # AI logic (to be handled by AI dev)
    if "budget" in message.lower():
        return "Great! Based on what you said, here are some gift ideas…"
    elif "birthday" in message.lower():
        return "Cool! Who is the gift for — friend, partner, sibling?"
    else:
        return "What's your budget for this gift?"


# class StartChatView(APIView):
#     permission_classes = [permissions.AllowAny]

#     def post(self, request):
        
        
#         session = ChatSession.objects.create(user=request.user if request.user.is_authenticated else None)
#         welcome_message = "Hi! Let’s find the perfect gift 🎁. What’s the occasion?"
#         cache_key = "shopify_all_products"
#         cached_data = cache.get(cache_key)
#         prducts = []
#         if cached_data:
#             products = cached_data
#         else:
#             result = fetch_all_shopify_products()
#             cache.set(cache_key, result, timeout=86400)
#             products = cached_data
            
#         ChatMessage.objects.create(session=session, sender="ai", message=welcome_message)
    
#         return Response({"session_id": session.session_id, "message": welcome_message}, status=201)

class StartChatView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        # Create a new chat session for the user
        session = ChatSession.objects.create(user=request.user if request.user.is_authenticated else None)
        welcome_message = "Hi! Let’s find the perfect gift 🎁. What’s the occasion?"
        
        # Check if products are cached
        cache_key = "shopify_all_products"
        cached_data = cache.get(cache_key)
        
        if cached_data:
            products = cached_data
        else:
            result = fetch_all_shopify_products()  # This function should return product data
            cache.set(cache_key, result, timeout=86400)  # Cache products for 1 day
            products = result
        
        # Save the welcome message in the chat
        ChatMessage.objects.create(session=session, sender="ai", message=welcome_message)
    
        return Response({"session_id": session.session_id, "message": welcome_message}, status=201)


class ChatRespondView(APIView):
    permission_classes = [permissions.AllowAny]

    @swagger_auto_schema(
        manual_parameters=[
            openapi.Parameter(
                'session_id',
                openapi.IN_QUERY,
                description="UUID of the ChatSession",
                type=openapi.TYPE_STRING
            )
        ]
    )
    def post(self, request):
        session_id = request.query_params.get("session_id")
        message = request.data.get("message")

        # Validate required parameters
        if not session_id or not message:
            return Response({"error": "Both session_id and message are required."}, status=400)

        # Retrieve chat session
        try:
            session = ChatSession.objects.get(session_id=session_id)
        except ChatSession.DoesNotExist:
            return Response({"error": "Invalid session ID"}, status=404)

        # Fetch product data from the cache or Shopify
        cache_key = "shopify_all_products"
        cached_data = cache.get(cache_key)
        
        if cached_data:
            products = cached_data
            # Pass message and product data to the chatbot for AI processing
            chat_response = run(message, products, flag=False) 
            print("==============",chat_response)
        else:
            result = fetch_all_shopify_products()  # This function should return product data
            cache.set(cache_key, result, timeout=86400)  # Cache products for 1 day
            products = result
            # Pass message and product data to the chatbot for AI processing
            chat_response = run(message, products, flag=True)
            print("true============",chat_response)

        # Save user message
        ChatMessage.objects.create(session=session, sender="user", message=message)

        # Handle AI response (products or recommendation)
        if isinstance(chat_response, str):
            # If the response is text (e.g., a conversation response)
            ai_message = chat_response
        elif isinstance(chat_response, str):
            ai_message = "I couldn't process that request. Please try again."
        else:
            # If the response is product list
            ai_message = "Here are some gift suggestions for you based on your preferences:\n"
            for product in chat_response:
                ai_message += f"{product['product_name']} - {product['description']} \n"

        # Save AI's response message
        ChatMessage.objects.create(session=session, sender="ai", message=ai_message)

        return Response({
            "message": ai_message,
            "is_completed": session.is_completed
        })
