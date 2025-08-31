import os

import shopify

access_token = os.getenv("ACCESS_TOKEN")
store_address = os.getenv("STORE_NAME")


def shopify_client():
    api_session = shopify.Session(store_address,'2023-01',access_token)
    shopify.ShopifyResource.activate_session(api_session)
    client = shopify.GraphQL()
    return client