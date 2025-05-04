from datetime import datetime

from flask_bcrypt import check_password_hash, generate_password_hash

from app import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    chats = db.relationship(
        "Chat", backref="user", lazy=True, cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password).decode("utf-8")

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "created_at": self.created_at.isoformat(),
        }


class Chat(db.Model):
    __tablename__ = "chats"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), default="New Chat")
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    messages = db.relationship(
        "Message", backref="chat", lazy=True, cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat(),
            "messages": [message.to_dict() for message in self.messages],
        }


class Message(db.Model):
    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True)
    chat_id = db.Column(db.Integer, db.ForeignKey("chats.id"), nullable=False)
    role = db.Column(db.String(10), nullable=False)  # 'user' or 'assistant'
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # For tracking product-related information
    referenced_products = db.relationship(
        "MessageProduct", backref="message", lazy=True, cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "chat_id": self.chat_id,
            "role": self.role,
            "content": self.content,
            "created_at": self.created_at.isoformat(),
            "products": [ref.to_dict() for ref in self.referenced_products],
        }


class KeepaProduct(db.Model):
    __tablename__ = "keepa_products"

    id = db.Column(db.Integer, primary_key=True)
    asin = db.Column(db.String(10), unique=True, nullable=False)
    title = db.Column(db.String(300), nullable=False)
    description = db.Column(db.Text)
    brand = db.Column(db.String(100))
    category = db.Column(db.String(100))
    current_price = db.Column(db.Float)
    price_history = db.Column(db.Text)  # JSON string of price history
    features = db.Column(db.Text)  # JSON string of product features
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "asin": self.asin,
            "title": self.title,
            "description": self.description,
            "brand": self.brand,
            "category": self.category,
            "current_price": self.current_price,
            "last_updated": self.last_updated.isoformat(),
        }


class MessageProduct(db.Model):
    __tablename__ = "message_products"

    id = db.Column(db.Integer, primary_key=True)
    message_id = db.Column(db.Integer, db.ForeignKey("messages.id"), nullable=False)
    product_id = db.Column(
        db.Integer, db.ForeignKey("keepa_products.id"), nullable=False
    )
    relevance_score = db.Column(
        db.Float
    )  # How relevant this product is to the message (0-1)

    # Relationships
    product = db.relationship("KeepaProduct", backref="message_references")

    def to_dict(self):
        return {
            "id": self.id,
            "message_id": self.message_id,
            "product": self.product.to_dict(),
            "relevance_score": self.relevance_score,
        }
