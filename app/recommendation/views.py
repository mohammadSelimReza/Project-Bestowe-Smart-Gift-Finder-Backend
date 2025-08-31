import json
import time

from django.core.cache import cache
# 
from django.core.serializers import serialize
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

# 
from app._ai.production_code import get_curated_recommendations,get_single_recommendation
# from app._ai import function_based_code

from app.recommendation.shopify.fetchShopifyProducts import \
    fetch_all_shopify_products


def fetchProductListFromShopify():
        cache_key = "shopify_all_products"
        cached_data = cache.get(cache_key)

        if cached_data:
            return cached_data

        try:
            result = fetch_all_shopify_products()
            cache.set(cache_key, result, timeout=86400)
            return result
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_404_NOT_FOUND)

class ShopifyProductView(APIView):
    def get(self, request):
        cache_key = "shopify_all_products"
        cached_data = cache.get(cache_key)

        if cached_data:
            return Response(cached_data)

        try:
            result = fetch_all_shopify_products()
            cache.set(cache_key, result, timeout=86400)
            return Response(result)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_404_NOT_FOUND)
        

class RecommendedProducts(APIView):
    def post(self, request):
        start = time.time()

        occasion = request.data.get("occasion")
        price = request.data.get("price")
        print("Input:", occasion, price)

        t1 = time.time()
        product_list = fetchProductListFromShopify()
        print(f"[Time] Fetched products in {time.time() - t1:.2f} sec")

        t2 = time.time()
        results = get_curated_recommendations(
            occasion=occasion,
            price_range=price,
            product_list=product_list
        )
        print(f"[Time] Recommendations in {time.time() - t2:.2f} sec")

        print(f"[Time] Total duration: {time.time() - start:.2f} sec")
        return Response(results)
        

class SingleRecommendProduct(APIView):
    def post(self, request):
        start = time.time()

        # Extracting user data (occasion, price, and additional preferences)
        user_data = request.data.get("user_data")
        occasion = user_data.get("occasion")
        price = user_data.get("price")

        print("User input for single recommendation:", user_data)

        # Fetch the full list of products (same as RecommendedProducts view)
        t1 = time.time()
        product_list = fetchProductListFromShopify()
        print(f"[Time] Fetched products in {time.time() - t1:.2f} sec")

        # Now filter the product list based on the occasion and price range
        filtered_products = get_curated_recommendations(
            occasion=occasion,
            price_range=price,
            product_list=product_list
        )

        # Pass the user preferences (including answers to additional questions) and the filtered products
        t2 = time.time()
        recommendation = get_single_recommendation(
            user_data=user_data, 
            product_list=filtered_products
        )
        print(f"[Time] Single recommendation in {time.time() - t2:.2f} sec")

        print(f"[Time] Total duration: {time.time() - start:.2f} sec")
        return Response(recommendation)
# occasion = request.data.get("occasion")
# price = request.data.get("price")


# option = "curated picks" = "personal match" = "shared giving"


# occasion = request.data.get("occasion")
# price = request.data.get("price")
# option = "curated picks"
# show them list based on these data and if they click it will redirect them to shopify 

# occasion = request.data.get("occasion")
# price = request.data.get("price")
# option = "personal match"
# response_data = []

# memory maker = ""
#  then only one product will be sbowng to get preference  
#  user can refresh it
# upon clicking buy now button,it will redirect to shopify

# occasion = request.data.get("occasion")
# price = request.data.get("price")
# option = "shared giving"
# list will be showing based on occassion and price and by clicking share now..
#  a gift pot will be created 

#in buy now all gift pot will be shown ..... and user can search his destinated user id using gift pot id
# there he can contribute others people ammount

