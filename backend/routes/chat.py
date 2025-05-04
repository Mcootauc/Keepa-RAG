import json

from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required
from services.rag_service import get_rag_response

from models import Chat, KeepaProduct, Message, MessageProduct, db

chat_bp = Blueprint("chat", __name__)


@chat_bp.route("/", methods=["GET"])
@jwt_required()
def get_chats():
    user_id = get_jwt_identity()

    chats = Chat.query.filter_by(user_id=user_id).order_by(Chat.created_at.desc()).all()

    return (
        jsonify(
            [
                {
                    "id": chat.id,
                    "title": chat.title,
                    "created_at": chat.created_at.isoformat(),
                }
                for chat in chats
            ]
        ),
        200,
    )


@chat_bp.route("/", methods=["POST"])
@jwt_required()
def create_chat():
    user_id = get_jwt_identity()
    data = request.get_json()

    title = data.get("title", "New Chat")

    new_chat = Chat(title=title, user_id=user_id)
    db.session.add(new_chat)
    db.session.commit()

    return jsonify(new_chat.to_dict()), 201


@chat_bp.route("/<int:chat_id>", methods=["GET"])
@jwt_required()
def get_chat(chat_id):
    user_id = get_jwt_identity()

    chat = Chat.query.filter_by(id=chat_id, user_id=user_id).first()
    if not chat:
        return {"error": "Chat not found"}, 404

    return jsonify(chat.to_dict()), 200


@chat_bp.route("/<int:chat_id>", methods=["PUT"])
@jwt_required()
def update_chat(chat_id):
    user_id = get_jwt_identity()

    chat = Chat.query.filter_by(id=chat_id, user_id=user_id).first()
    if not chat:
        return {"error": "Chat not found"}, 404

    data = request.get_json()
    if "title" in data:
        chat.title = data["title"]

    db.session.commit()

    return jsonify(chat.to_dict()), 200


@chat_bp.route("/<int:chat_id>", methods=["DELETE"])
@jwt_required()
def delete_chat(chat_id):
    user_id = get_jwt_identity()

    chat = Chat.query.filter_by(id=chat_id, user_id=user_id).first()
    if not chat:
        return {"error": "Chat not found"}, 404

    db.session.delete(chat)
    db.session.commit()

    return {"message": "Chat deleted successfully"}, 200


@chat_bp.route("/<int:chat_id>/messages", methods=["GET"])
@jwt_required()
def get_messages(chat_id):
    user_id = get_jwt_identity()

    chat = Chat.query.filter_by(id=chat_id, user_id=user_id).first()
    if not chat:
        return {"error": "Chat not found"}, 404

    messages = (
        Message.query.filter_by(chat_id=chat_id).order_by(Message.created_at).all()
    )

    return jsonify([message.to_dict() for message in messages]), 200


@chat_bp.route("/<int:chat_id>/messages", methods=["POST"])
@jwt_required()
def send_message(chat_id):
    user_id = get_jwt_identity()

    chat = Chat.query.filter_by(id=chat_id, user_id=user_id).first()
    if not chat:
        return {"error": "Chat not found"}, 404

    data = request.get_json()
    if not data.get("content"):
        return {"error": "Message content is required"}, 400

    # Create user message
    user_message = Message(chat_id=chat_id, role="user", content=data["content"])
    db.session.add(user_message)
    db.session.flush()  # Get the ID without committing

    # Get chat history
    max_history = current_app.config.get("MAX_HISTORY_LENGTH", 10)
    history = (
        Message.query.filter_by(chat_id=chat_id)
        .order_by(Message.created_at.desc())
        .limit(max_history)
        .all()
    )
    history = [{"role": msg.role, "content": msg.content} for msg in reversed(history)]
    history.append({"role": "user", "content": data["content"]})

    # Get RAG response with product information
    rag_response = get_rag_response(data["content"], history)

    # Create assistant message
    assistant_message = Message(
        chat_id=chat_id, role="assistant", content=rag_response["text"]
    )
    db.session.add(assistant_message)
    db.session.flush()  # Get the ID without committing

    # Process any products returned by the RAG service
    if "products" in rag_response:
        for product_data in rag_response["products"]:
            # Check if we already have this product in our database
            product = KeepaProduct.query.filter_by(asin=product_data["asin"]).first()

            if not product:
                # Create a new product record
                product = KeepaProduct(
                    asin=product_data["asin"],
                    title=product_data["title"],
                    description=product_data.get("description", ""),
                    brand=product_data.get("brand", ""),
                    category=product_data.get("category", ""),
                    current_price=product_data.get("current_price"),
                    price_history=json.dumps(product_data.get("price_history", [])),
                    features=json.dumps(product_data.get("features", [])),
                )
                db.session.add(product)
                db.session.flush()

            # Create the message-product relationship
            message_product = MessageProduct(
                message_id=assistant_message.id,
                product_id=product.id,
                relevance_score=product_data.get("relevance_score", 1.0),
            )
            db.session.add(message_product)

    # Commit all changes at once
    db.session.commit()

    # Update chat title if it's the first message
    if chat.title == "New Chat" and len(chat.messages) <= 2:
        # Use the first few words of the user's first message as the chat title
        words = data["content"].split()
        title = " ".join(words[:5]) + ("..." if len(words) > 5 else "")
        chat.title = title
        db.session.commit()

    return jsonify(assistant_message.to_dict()), 201
