# BasilBoys Chat Backend

A Flask backend for a RAG-based chat application that uses the Keepa API to provide product data.

## Features

- User authentication with JWT tokens
- Conversation/chat history storage
- Integration with Keepa API for product data
- Ready to integrate with a RAG model for AI-powered responses

## Requirements

- Python 3.8+
- Keepa API key
- RAG model service (integration documented below)

## Setup

1. Clone this repository:

   ```
   git clone <repository-url>
   cd basilboyschat/backend
   ```

2. Create and activate a virtual environment:

   ```
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. Install dependencies:

   ```
   pip install -r requirements.txt
   ```

4. Set environment variables (or create a .env file):

   ```
   FLASK_APP=app.py
   FLASK_DEBUG=True
   SECRET_KEY=your-secret-key
   JWT_SECRET_KEY=your-jwt-secret
   KEEPA_API_KEY=your-keepa-api-key
   MODEL_URI=http://localhost:8000
   ```

5. Run the application:
   ```
   flask run
   ```

## API Endpoints

### Authentication

- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Log in a user
- `GET /api/auth/me` - Get current user profile
- `PUT /api/auth/me` - Update user profile

### Chats

- `GET /api/chat/` - List user's chats
- `POST /api/chat/` - Create a new chat
- `GET /api/chat/<chat_id>` - Get a specific chat
- `PUT /api/chat/<chat_id>` - Update a chat
- `DELETE /api/chat/<chat_id>` - Delete a chat
- `GET /api/chat/<chat_id>/messages` - Get chat messages
- `POST /api/chat/<chat_id>/messages` - Send a message and get AI response

### Keepa Product Data

- `GET /api/keepa/search?q=<query>&category=<category>` - Search for products
- `GET /api/keepa/product/<asin>` - Get product details
- `POST /api/keepa/product/<asin>/refresh` - Refresh product data

## RAG Model Integration

This backend expects a RAG model service running at the URL specified in `MODEL_URI`. The service should expose an endpoint at `/generate` that accepts POST requests with the following JSON body:

```json
{
  "query": "User's message text",
  "history": [
    { "role": "user", "content": "Previous user message" },
    { "role": "assistant", "content": "Previous assistant response" }
  ],
  "product_mentions": ["list", "of", "detected", "products"]
}
```

The response should be in the following format:

```json
{
  "text": "The generated response text",
  "products": [
    {
      "asin": "B0123456789",
      "title": "Product Title",
      "description": "Product description",
      "brand": "Brand name",
      "category": "Category",
      "current_price": 99.99,
      "price_history": [...],
      "features": [...],
      "relevance_score": 0.92
    }
  ]
}
```

## Database Schema

The application uses SQLite with the following main tables:

- `users` - User accounts
- `chats` - Conversation containers
- `messages` - Individual messages in chats
- `keepa_products` - Product data from Keepa
- `message_products` - Linking messages to referenced products
