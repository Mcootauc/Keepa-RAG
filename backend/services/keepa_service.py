import json
import time

import requests
from flask import current_app


class KeepaAPIError(Exception):
    pass


def get_keepa_client():
    """Get a configured Keepa API client."""
    api_key = current_app.config.get("KEEPA_API_KEY")
    if not api_key:
        raise KeepaAPIError("Keepa API key not configured")
    return api_key


def search_products(query, category=None, limit=10):
    """
    Search for products on Keepa using their API.

    Args:
        query (str): Search keywords
        category (str, optional): Category to filter by
        limit (int, optional): Maximum number of results to return

    Returns:
        list: List of product dictionaries
    """
    api_key = get_keepa_client()

    # Build the API request
    params = {
        "key": api_key,
        "domain": 1,  # 1 for com, 2 for co.uk, etc.
        "type": "search",
        "term": query,
        "limit": limit,
    }

    if category:
        params["category"] = category

    try:
        response = requests.get("https://api.keepa.com/search", params=params)
        response.raise_for_status()

        data = response.json()

        if "error" in data:
            raise KeepaAPIError(f"Keepa API error: {data['error']}")

        # Process search results
        results = []
        for product in data.get("products", []):
            product_data = {
                "asin": product.get("asin"),
                "title": product.get("title"),
                "brand": product.get("brand"),
                "category": product.get("categoryName"),
                "current_price": product.get("current_price"),
                "features": product.get("features", []),
                "price_history": [],  # Basic info doesn't include price history
            }
            results.append(product_data)

        return results

    except requests.RequestException as e:
        raise KeepaAPIError(f"Keepa API request error: {str(e)}")


def get_product_details(asin):
    """
    Get detailed information for a specific product from Keepa.

    Args:
        asin (str): Amazon ASIN (product ID)

    Returns:
        dict: Product details dictionary
    """
    api_key = get_keepa_client()

    # Build the API request
    params = {
        "key": api_key,
        "domain": 1,  # 1 for com, 2 for co.uk, etc.
        "asin": asin,
        "history": 1,  # Include price history
        "stats": 90,  # Get statistics for the last 90 days
    }

    try:
        response = requests.get("https://api.keepa.com/product", params=params)
        response.raise_for_status()

        data = response.json()

        if "error" in data:
            raise KeepaAPIError(f"Keepa API error: {data['error']}")

        products = data.get("products", [])
        if not products or len(products) == 0:
            raise KeepaAPIError(f"Product with ASIN {asin} not found")

        product = products[0]

        # Process the product details
        product_data = {
            "asin": product.get("asin"),
            "title": product.get("title"),
            "description": product.get("description", ""),
            "brand": product.get("brand"),
            "category": product.get("categoryName"),
            "features": product.get("features", []),
            "current_price": None,
            "price_history": [],
        }

        # Extract current price and price history
        if "csv" in product and "AMAZON" in product.get("csv", {}):
            price_data = product["csv"]["AMAZON"]

            # Process price history (simplified)
            price_history = []
            if price_data and len(price_data) >= 2:
                timestamps = price_data[0]
                prices = price_data[1]

                for i in range(len(timestamps)):
                    if i < len(prices):
                        # Convert Keepa's price format (multiplied by 100)
                        price = prices[i] / 100.0 if prices[i] > 0 else None
                        # Convert timestamp from Keepa format (minutes since epoch) to Unix timestamp
                        timestamp = timestamps[i] * 60 if timestamps[i] > 0 else None

                        if price is not None and timestamp is not None:
                            price_history.append(
                                {"timestamp": timestamp, "price": price}
                            )

            # Set current price as the most recent valid price
            if price_history:
                product_data["current_price"] = price_history[-1]["price"]

            product_data["price_history"] = price_history

        return product_data

    except requests.RequestException as e:
        raise KeepaAPIError(f"Keepa API request error: {str(e)}")


def refresh_product(asin):
    """
    Explicitly request fresh data from Amazon through Keepa.
    This can help when a product needs to be updated more frequently.

    Args:
        asin (str): Amazon ASIN (product ID)

    Returns:
        dict: Updated product details
    """
    api_key = get_keepa_client()

    # Build the request to trigger a product update
    params = {"key": api_key, "domain": 1, "asin": asin}

    try:
        # First request an update
        update_response = requests.get(
            "https://api.keepa.com/product", params={**params, "update": 1}
        )
        update_response.raise_for_status()

        update_data = update_response.json()

        if "error" in update_data:
            raise KeepaAPIError(f"Keepa API error: {update_data['error']}")

        # Wait a moment for the update to process
        time.sleep(2)

        # Then get the updated product data
        return get_product_details(asin)

    except requests.RequestException as e:
        raise KeepaAPIError(f"Keepa API request error: {str(e)}")
