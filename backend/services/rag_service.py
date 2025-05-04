import json
import re

import requests
from flask import current_app


class RAGServiceError(Exception):
    pass


def extract_product_mentions(text):
    """
    Extract potential product mentions from text.
    This is a simple pattern matching to look for potential Amazon ASINs
    or product references that can be used to query Keepa.

    Args:
        text (str): The text to analyze

    Returns:
        list: Possible product keywords or identifiers
    """
    # Look for ASIN patterns (10 character alphanumeric)
    asin_pattern = r"\b[A-Z0-9]{10}\b"
    asins = re.findall(asin_pattern, text)

    # Extract potential product names (simplistic approach)
    # Look for phrases that might indicate product references
    product_indicators = [
        r'"([^"]+)"',  # Quoted product names
        r"about the ([^.,]+)",  # "about the X" phrases
        r"looking for (?:a|an) ([^.,]+)",  # "looking for a X" phrases
        r"interested in (?:a|an) ([^.,]+)",  # "interested in a X" phrases
        r"(?:buy|purchase|find) (?:a|an) ([^.,]+)",  # Purchase intent phrases
    ]

    product_mentions = []
    for pattern in product_indicators:
        matches = re.findall(pattern, text, re.IGNORECASE)
        product_mentions.extend(matches)

    # Combine ASINs and potential product mentions
    return list(set(asins + product_mentions))


def get_rag_response(query, history=None):
    """
    Get a response from the RAG service, augmented with Keepa product data.

    Args:
        query (str): The user's question or message
        history (list, optional): List of previous messages in the conversation

    Returns:
        dict: Response with text and referenced products
    """
    model_uri = current_app.config.get("MODEL_URI", "http://localhost:8000")

    if not history:
        history = []

    # Extract potential product mentions from the query
    product_mentions = extract_product_mentions(query)

    try:
        # Prepare the request to the RAG model service
        payload = {
            "query": query,
            "history": history,
            "product_mentions": product_mentions,
        }

        # Make the request to the RAG model service
        response = requests.post(
            f"{model_uri}/generate",
            json=payload,
            headers={"Content-Type": "application/json"},
        )
        response.raise_for_status()

        result = response.json()

        # Check if the response has the expected format
        if "text" not in result:
            raise RAGServiceError("Invalid response format from RAG service")

        return result

    except requests.RequestException as e:
        # If the RAG service is unavailable, provide a fallback response
        error_message = f"Error communicating with RAG service: {str(e)}"
        print(error_message)  # Log the error

        # Return a fallback response
        return {
            "text": "I'm sorry, I'm having trouble accessing product information right now. Please try again later or rephrase your question."
        }


def analyze_message_for_products(message_text):
    """
    Analyze a message to find potential product references for RAG augmentation.
    This would be used to pre-process user messages before sending to the RAG model.

    Args:
        message_text (str): The message to analyze

    Returns:
        list: List of potential product keywords or identifiers
    """
    # This is a simplified version - the actual implementation would likely use
    # more sophisticated NLP techniques or a separate model for entity extraction

    # Extract potential product mentions
    product_mentions = extract_product_mentions(message_text)

    # Additional analysis could be done here, such as:
    # - Sentiment analysis for product opinions
    # - Intent classification (comparing products, seeking recommendations, etc.)
    # - Entity recognition for brands, categories, features

    return product_mentions
