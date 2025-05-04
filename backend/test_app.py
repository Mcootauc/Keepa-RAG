import json
import os
import time
import unittest
from unittest.mock import patch

import requests

from app import create_app
from models import Chat, KeepaProduct, Message, User, db

# Test configuration
TEST_CONFIG = {
    "TESTING": True,
    "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    "SQLALCHEMY_TRACK_MODIFICATIONS": False,
    "JWT_SECRET_KEY": "test-jwt-secret",
    "SECRET_KEY": "test-secret-key",
    "KEEPA_API_KEY": "test-keepa-api-key",
    "MODEL_URI": "http://localhost:8000",
}


class BasilBoysChatTestCase(unittest.TestCase):
    """Test case for BasilBoys Chat API."""

    def setUp(self):
        """Set up test client and database."""
        self.app = create_app(TEST_CONFIG)
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()

            # Create test user
            test_user = User(username="testuser", email="test@example.com")
            test_user.set_password("password123")
            db.session.add(test_user)
            db.session.commit()

            # Log in to get JWT token
            response = self.client.post(
                "/api/auth/login",
                json={"username": "testuser", "password": "password123"},
            )
            data = json.loads(response.data)
            self.token = data["access_token"]
            self.headers = {"Authorization": f"Bearer {self.token}"}

    def tearDown(self):
        """Clean up after tests."""
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    # Auth Tests
    def test_register_user(self):
        """Test user registration."""
        response = self.client.post(
            "/api/auth/register",
            json={
                "username": "newuser",
                "email": "new@example.com",
                "password": "newpassword123",
            },
        )
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertIn("access_token", data)
        self.assertEqual(data["user"]["username"], "newuser")

    def test_register_user_missing_fields(self):
        """Test user registration with missing fields."""
        response = self.client.post(
            "/api/auth/register",
            json={
                "username": "newuser",
                # Missing email and password
            },
        )
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn("error", data)

    def test_register_user_duplicate_username(self):
        """Test user registration with duplicate username."""
        response = self.client.post(
            "/api/auth/register",
            json={
                "username": "testuser",  # Already exists
                "email": "new@example.com",
                "password": "newpassword123",
            },
        )
        self.assertEqual(response.status_code, 409)
        data = json.loads(response.data)
        self.assertIn("error", data)

    def test_login_user(self):
        """Test user login."""
        response = self.client.post(
            "/api/auth/login", json={"username": "testuser", "password": "password123"}
        )
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn("access_token", data)

    def test_login_user_invalid_credentials(self):
        """Test user login with invalid credentials."""
        response = self.client.post(
            "/api/auth/login",
            json={"username": "testuser", "password": "wrongpassword"},
        )
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertIn("error", data)

    def test_login_user_missing_fields(self):
        """Test user login with missing fields."""
        response = self.client.post(
            "/api/auth/login", json={"username": "testuser"}  # Missing password
        )
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn("error", data)

    def test_get_profile(self):
        """Test getting user profile."""
        response = self.client.get("/api/auth/me", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data["username"], "testuser")

    def test_get_profile_no_auth(self):
        """Test getting user profile without auth token."""
        response = self.client.get("/api/auth/me")  # No auth header
        self.assertEqual(response.status_code, 401)

    # Chat Tests
    def test_create_chat(self):
        """Test creating a new chat."""
        response = self.client.post(
            "/api/chat/", json={"title": "Test Chat"}, headers=self.headers
        )
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data["title"], "Test Chat")

        return data["id"]  # Return chat_id for later tests

    def test_create_chat_no_title(self):
        """Test creating a chat without specifying a title."""
        response = self.client.post("/api/chat/", json={}, headers=self.headers)
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data["title"], "New Chat")  # Should use default title

    def test_get_chats(self):
        """Test getting all chats."""
        # Create a chat first
        self.test_create_chat()

        response = self.client.get("/api/chat/", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIsInstance(data, list)
        self.assertTrue(len(data) > 0)

    def test_get_chat_not_found(self):
        """Test getting a chat that doesn't exist."""
        response = self.client.get(
            "/api/chat/99999", headers=self.headers  # Non-existent chat ID
        )
        self.assertEqual(response.status_code, 404)

    @patch("services.rag_service.requests.post")
    def test_send_message(self, mock_post):
        """Test sending a message and getting a response."""
        # Mock the RAG service response
        mock_response = {
            "text": "This is a test response from the RAG model.",
            "products": [
                {
                    "asin": "B0123456789",
                    "title": "Test Product",
                    "description": "Test product description",
                    "brand": "Test Brand",
                    "category": "Test Category",
                    "current_price": 99.99,
                    "price_history": [],
                    "features": [],
                    "relevance_score": 0.95,
                }
            ],
        }
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = mock_response

        # Create a chat
        chat_id = self.test_create_chat()

        # Send a message
        response = self.client.post(
            f"/api/chat/{chat_id}/messages",
            json={"content": "Test message about B0123456789"},
            headers=self.headers,
        )

        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data["role"], "assistant")
        self.assertEqual(data["content"], mock_response["text"])

    @patch("services.rag_service.requests.post")
    def test_send_message_empty_content(self, mock_post):
        """Test sending a message with empty content."""
        chat_id = self.test_create_chat()

        response = self.client.post(
            f"/api/chat/{chat_id}/messages",
            json={"content": ""},
            headers=self.headers,
        )

        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn("error", data)

    def test_get_messages(self):
        """Test getting all messages in a chat."""
        # Create a chat and send a message
        with patch("services.rag_service.requests.post") as mock_post:
            mock_post.return_value.status_code = 200
            mock_post.return_value.json.return_value = {
                "text": "Test response",
                "products": [],
            }

            chat_id = self.test_create_chat()

            self.client.post(
                f"/api/chat/{chat_id}/messages",
                json={"content": "Test message"},
                headers=self.headers,
            )

        response = self.client.get(
            f"/api/chat/{chat_id}/messages", headers=self.headers
        )

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIsInstance(data, list)
        self.assertTrue(len(data) > 0)

    # Keepa API Tests
    @patch("services.keepa_service.requests.get")
    def test_keepa_search(self, mock_get):
        """Test searching for products via Keepa API."""
        # Mock Keepa API response
        mock_keepa_products = {
            "products": [
                {
                    "asin": "B0123456789",
                    "title": "Test Product 1",
                    "brand": "Test Brand",
                    "categoryName": "Test Category",
                    "features": ["Feature 1", "Feature 2"],
                },
                {
                    "asin": "B9876543210",
                    "title": "Test Product 2",
                    "brand": "Another Brand",
                    "categoryName": "Different Category",
                    "features": ["Feature A", "Feature B"],
                },
            ]
        }

        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = mock_keepa_products

        response = self.client.get(
            "/api/keepa/search?q=test+product", headers=self.headers
        )

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIsInstance(data, list)
        self.assertEqual(len(data), 2)

    @patch("services.keepa_service.requests.get")
    def test_keepa_search_empty_query(self, mock_get):
        """Test searching with empty query."""
        response = self.client.get("/api/keepa/search", headers=self.headers)

        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertIn("error", data)

    @patch("services.keepa_service.requests.get")
    def test_keepa_search_error_handling(self, mock_get):
        """Test error handling in Keepa search."""
        # Simulate API error
        mock_get.side_effect = Exception("API error")

        response = self.client.get("/api/keepa/search?q=test", headers=self.headers)

        self.assertEqual(response.status_code, 500)
        data = json.loads(response.data)
        self.assertIn("error", data)

    @patch("services.keepa_service.requests.get")
    def test_get_product_details(self, mock_get):
        """Test getting product details from Keepa API."""
        # Mock Keepa API response
        mock_product_response = {
            "products": [
                {
                    "asin": "B0123456789",
                    "title": "Test Product Detail",
                    "description": "Detailed test product description",
                    "brand": "Test Brand",
                    "categoryName": "Test Category",
                    "features": ["Feature 1", "Feature 2"],
                    "csv": {
                        "AMAZON": [
                            [1614556800],  # Timestamps (minutes since epoch)
                            [9999],  # Prices (cents)
                        ]
                    },
                }
            ]
        }

        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = mock_product_response

        response = self.client.get(
            "/api/keepa/product/B0123456789", headers=self.headers
        )

        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data["asin"], "B0123456789")
        self.assertEqual(data["title"], "Test Product Detail")

    @patch("services.keepa_service.requests.get")
    def test_get_product_details_not_found(self, mock_get):
        """Test getting details for a product that doesn't exist."""
        mock_product_response = {"products": []}

        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = mock_product_response

        response = self.client.get(
            "/api/keepa/product/NOTEXIST123", headers=self.headers
        )

        self.assertEqual(response.status_code, 500)
        data = json.loads(response.data)
        self.assertIn("error", data)

    # RAG Service Tests
    def test_extract_product_mentions(self):
        """Test extracting product mentions from text."""
        from services.rag_service import extract_product_mentions

        # Test with an ASIN
        text = "I want to know about the product B0123456789"
        mentions = extract_product_mentions(text)
        self.assertIn("B0123456789", mentions)

        # Test with quoted product name
        text = 'Can you tell me about the "Test Product" and its features?'
        mentions = extract_product_mentions(text)
        self.assertIn("Test Product", mentions)

        # Test with looking for phrases
        text = "I'm looking for a good laptop under $1000"
        mentions = extract_product_mentions(text)
        self.assertIn("good laptop", mentions)

    def test_extract_product_mentions_edge_cases(self):
        """Test extracting product mentions with edge cases."""
        from services.rag_service import extract_product_mentions

        # Empty text
        text = ""
        mentions = extract_product_mentions(text)
        self.assertEqual(len(mentions), 0)

        # Very long text
        text = "a" * 10000
        mentions = extract_product_mentions(text)  # Should not crash

        # Multiple ASINs in one text
        text = "I want to compare B0123456789 and B9876543210"
        mentions = extract_product_mentions(text)
        self.assertIn("B0123456789", mentions)
        self.assertIn("B9876543210", mentions)

    @patch("services.rag_service.requests.post")
    def test_get_rag_response(self, mock_post):
        """Test getting response from RAG service."""
        from services.rag_service import get_rag_response

        mock_response = {
            "text": "This is a test response",
            "products": [
                {
                    "asin": "B0123456789",
                    "title": "Test Product",
                    "description": "Description",
                    "brand": "Brand",
                    "category": "Category",
                    "current_price": 99.99,
                    "features": [],
                    "price_history": [],
                    "relevance_score": 0.9,
                }
            ],
        }

        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = mock_response

        with self.app.app_context():
            response = get_rag_response("Tell me about the Test Product")

            self.assertEqual(response["text"], mock_response["text"])
            self.assertEqual(len(response["products"]), 1)
            self.assertEqual(response["products"][0]["asin"], "B0123456789")

    def test_rag_service_error_handling(self):
        """Test RAG service error handling."""
        from services.rag_service import get_rag_response

        with patch("services.rag_service.requests.post") as mock_post:
            # Simulate a connection error
            mock_post.side_effect = requests.RequestException("Connection error")

            with self.app.app_context():
                response = get_rag_response("This should fail")

                # Should return a fallback response
                self.assertIn("I'm sorry", response["text"])
                self.assertNotIn("products", response)

    @patch("services.rag_service.requests.post")
    def test_rag_service_invalid_response(self, mock_post):
        """Test RAG service with invalid response format."""
        from services.rag_service import get_rag_response

        # Missing required 'text' field
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {"products": []}

        with self.app.app_context():
            # Should handle the invalid response
            with self.assertRaises(Exception):
                response = get_rag_response("Invalid response")


if __name__ == "__main__":
    unittest.main()
