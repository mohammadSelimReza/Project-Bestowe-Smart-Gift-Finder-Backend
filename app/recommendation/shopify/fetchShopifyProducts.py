import html
import json

from app.recommendation.shopify.shopifyClient import shopify, shopify_client


def fetch_all_shopify_products():
    client = shopify_client()

    query = """
    query GetAllProducts($cursor: String) {
      products(first: 50, after: $cursor) {
        edges {
          node {
            title
            description
            onlineStoreUrl
            images(first: 1) {
              edges {
                node {
                  url
                }
              }
            }
            variants(first: 1) {
              edges {
                node {
                  price
                }
              }
            }
          }
        }
        pageInfo {
          hasNextPage
          endCursor
        }
      }
    }
    """

    all_products = []
    cursor = None

    while True:
        variables = {"cursor": cursor} if cursor else {}
        raw_response = client.execute(query=query, variables=variables)
        response = json.loads(raw_response)

        data = response["data"]["products"]

        for edge in data["edges"]:
            node = edge["node"]
            name = node["title"]
            description = html.unescape(node.get("description", ""))
            url = node.get("onlineStoreUrl")
            image = (
                node["images"]["edges"][0]["node"]["url"]
                if node["images"]["edges"]
                else None
            )
            price = (
                node["variants"]["edges"][0]["node"]["price"]
                if node["variants"]["edges"]
                else None
            )

            formatted_product = {
                "name": name,
                "description": description,
                "image": image,
                "price": price,
                "url": url,
            }
            all_products.append(formatted_product)

        if data["pageInfo"]["hasNextPage"]:
            cursor = data["pageInfo"]["endCursor"]
        else:
            break

    shopify.ShopifyResource.clear_session()
    return all_products
