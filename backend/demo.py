#!/usr/bin/env python
"""
Demo script to showcase BasilBoys Chat application functionality.
This script demonstrates the core features of the application using test data
and mock responses for the Keepa API and RAG model service.
"""

import json
import os
import sys
import time
from unittest.mock import patch

from app import create_app
from models import Chat, KeepaProduct, Message, User, db

# Demo configuration
DEMO_CONFIG = {
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite:///demo.db",
    "SQLALCHEMY_TRACK_MODIFICATIONS": False,
    "JWT_SECRET_KEY": "demo-jwt-secret",
    "SECRET_KEY": "demo-secret-key",
    "KEEPA_API_KEY": "demo-keepa-api-key",
    "MODEL_URI": "http://localhost:8000",
}

# Mock data
MOCK_PRODUCTS = [
    {
        "asin": "B07PVCVBN7",
        "title": "Apple AirPods Pro",
        "description": "Active Noise Cancellation for immersive sound. Transparency mode for hearing what's happening around you.",
        "brand": "Apple",
        "category": "Electronics",
        "current_price": 219.99,
        "features": [
            "Active Noise Cancellation",
            "Transparency mode",
            "Adaptive EQ",
            "Sweat and water resistant",
        ],
    },
    {
        "asin": "B08L5TNJHG",
        "title": "Sony WH-1000XM4 Wireless Noise Canceling Overhead Headphones",
        "description": "Industry-leading noise canceling with Dual Noise Sensor technology",
        "brand": "Sony",
        "category": "Electronics",
        "current_price": 348.00,
        "features": [
            "Digital noise cancellation",
            "Speak-to-chat technology",
            "30-hour battery life",
            "Touch sensor controls",
        ],
    },
    {
        "asin": "B08J6114WK",
        "title": "Samsung Galaxy S21 Ultra 5G",
        "description": "Pro-grade Camera with 100x Space Zoom and 8K Video",
        "brand": "Samsung",
        "category": "Electronics",
        "current_price": 1199.99,
        "features": [
            "5G Connectivity",
            "5nm Processor",
            "108MP Camera",
            "5000mAh Battery",
        ],
    },
]

MOCK_RAG_RESPONSES = {
    "headphones": {
        "text": "Based on your interest in headphones, I found two popular options: the Apple AirPods Pro and the Sony WH-1000XM4. The AirPods Pro feature active noise cancellation and are water-resistant, currently priced at $219.99. The Sony WH-1000XM4 offers industry-leading noise cancellation with a 30-hour battery life at $348.00. Both are highly rated, but the Sony has better battery life while the AirPods Pro has better integration with Apple devices.",
        "products": [MOCK_PRODUCTS[0], MOCK_PRODUCTS[1]],
    },
    "phone": {
        "text": "The Samsung Galaxy S21 Ultra 5G is a high-end smartphone with a pro-grade camera system featuring 100x Space Zoom and 8K video recording. It has a powerful 5nm processor, 5G connectivity, and a large 5000mAh battery. Currently priced at $1199.99, it's in the premium smartphone category. Would you like to know more specific details about its features?",
        "products": [MOCK_PRODUCTS[2]],
    },
    "default": {
        "text": "I don't have specific product information about that. Would you like me to help you find information on popular electronics like headphones or smartphones?",
        "products": [],
    },
}


def print_header(text):
    """Print a formatted header."""
    print("\n" + "=" * 80)
    print(f" {text} ".center(80, "="))
    print("=" * 80 + "\n")


def print_json(data):
    """Print formatted JSON data."""
    print(json.dumps(data, indent=2))
    print()


def mock_keepa_search(*args, **kwargs):
    """Mock Keepa search function."""
    query = args[0].lower() if args else ""

    if "headphone" in query or "airpod" in query:
        return [MOCK_PRODUCTS[0], MOCK_PRODUCTS[1]]
    elif "phone" in query or "samsung" in query or "galaxy" in query:
        return [MOCK_PRODUCTS[2]]
    else:
        return []


def mock_rag_response(*args, **kwargs):
    """Mock RAG model response function."""
    query = args[0].lower() if args else ""

    if "headphone" in query or "airpod" in query or "sony" in query:
        return MOCK_RAG_RESPONSES["headphones"]
    elif "phone" in query or "samsung" in query or "galaxy" in query:
        return MOCK_RAG_RESPONSES["phone"]
    else:
        return MOCK_RAG_RESPONSES["default"]


def run_demo():
    """Run the demo."""
    # Create app and context
    app = create_app(DEMO_CONFIG)

    with app.app_context():
        print_header("BasilBoys Chat Demo")
        print(
            "This demo showcases the functionality of the BasilBoys Chat application."
        )
        print(
            "It uses mock data to simulate interactions with the Keepa API and RAG model."
        )

        # Setup database
        print("\nSetting up database...")
        db.drop_all()
        db.create_all()

        # Create a demo user
        print("\nCreating demo user...")
        demo_user = User(username="demo_user", email="demo@example.com")
        demo_user.set_password("password123")
        db.session.add(demo_user)
        db.session.commit()
        print(f"User created: {demo_user.username} (ID: {demo_user.id})")

        # Mock patches
        keepa_search_patch = patch(
            "services.keepa_service.search_products", side_effect=mock_keepa_search
        )
        keepa_details_patch = patch(
            "services.keepa_service.get_product_details",
            side_effect=lambda asin: next(
                (p for p in MOCK_PRODUCTS if p["asin"] == asin), None
            ),
        )
        rag_response_patch = patch(
            "services.rag_service.get_rag_response", side_effect=mock_rag_response
        )

        # Start patches
        keepa_search_patch.start()
        keepa_details_patch.start()
        rag_response_patch.start()

        try:
            # Demo 1: Create a new chat
            print_header("Demo 1: Creating a New Chat")
            chat = Chat(title="Electronics Discussion", user_id=demo_user.id)
            db.session.add(chat)
            db.session.commit()
            print(f"Chat created: {chat.title} (ID: {chat.id})")

            # Demo 2: Search for products
            print_header("Demo 2: Searching for Products")
            print("Searching for 'headphones'...")
            results = mock_keepa_search("headphones")
            print(f"Found {len(results)} products:")
            for i, product in enumerate(results):
                print(f"{i+1}. {product['title']} - ${product['current_price']}")

            # Add products to the database
            print("\nAdding products to the database...")
            for product in MOCK_PRODUCTS:
                db_product = KeepaProduct(
                    asin=product["asin"],
                    title=product["title"],
                    description=product.get("description", ""),
                    brand=product.get("brand", ""),
                    category=product.get("category", ""),
                    current_price=product.get("current_price"),
                    features=json.dumps(product.get("features", [])),
                    price_history=json.dumps([]),
                )
                db.session.add(db_product)
            db.session.commit()
            print("Products added to the database.")

            # Demo 3: Send message and get response
            print_header("Demo 3: Chat Conversation")

            # User message 1
            user_message = (
                "I'm looking for wireless headphones with good noise cancellation"
            )
            print(f"\nUser: {user_message}")

            # Add to database
            message1 = Message(chat_id=chat.id, role="user", content=user_message)
            db.session.add(message1)
            db.session.flush()

            # Get response
            response1 = mock_rag_response(user_message)
            print(f"\nAssistant: {response1['text']}")

            # Add response to database
            assistant_message1 = Message(
                chat_id=chat.id, role="assistant", content=response1["text"]
            )
            db.session.add(assistant_message1)
            db.session.commit()

            # User message 2
            time.sleep(1)  # Pause for effect
            user_message2 = "What about the Samsung Galaxy S21? How is its camera?"
            print(f"\nUser: {user_message2}")

            # Add to database
            message2 = Message(chat_id=chat.id, role="user", content=user_message2)
            db.session.add(message2)
            db.session.flush()

            # Get response
            response2 = mock_rag_response(user_message2)
            print(f"\nAssistant: {response2['text']}")

            # Add response to database
            assistant_message2 = Message(
                chat_id=chat.id, role="assistant", content=response2["text"]
            )
            db.session.add(assistant_message2)
            db.session.commit()

            # Demo 4: Retrieve chat history
            print_header("Demo 4: Retrieving Chat History")
            messages = (
                Message.query.filter_by(chat_id=chat.id)
                .order_by(Message.created_at)
                .all()
            )
            print(f"Chat: {chat.title}")
            print(f"Number of messages: {len(messages)}")
            print("\nConversation:")
            for msg in messages:
                role = "User" if msg.role == "user" else "Assistant"
                print(f"\n{role}: {msg.content}")

            # Demo 5: Product details
            print_header("Demo 5: Product Details")
            product = KeepaProduct.query.filter_by(asin="B07PVCVBN7").first()
            print(f"Product: {product.title}")
            print(f"Brand: {product.brand}")
            print(f"Price: ${product.current_price}")
            print(f"Category: {product.category}")
            print("Features:")
            for feature in json.loads(product.features):
                print(f"- {feature}")

            print_header("Demo Complete")
            print("This concludes the BasilBoys Chat demo.")
            print(
                "In a real application, these interactions would use the actual Keepa API"
            )
            print(
                "and a RAG model service to provide real product information and intelligent responses."
            )

        finally:
            # Stop patches
            keepa_search_patch.stop()
            keepa_details_patch.stop()
            rag_response_patch.stop()


if __name__ == "__main__":
    run_demo()
