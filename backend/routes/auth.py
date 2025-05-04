from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required

from models import User, db

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()

    # Validate input
    required_fields = ["username", "email", "password"]
    for field in required_fields:
        if field not in data:
            return {"error": f"Missing required field: {field}"}, 400

    # Check if username or email already exists
    if User.query.filter_by(username=data["username"]).first():
        return {"error": "Username already exists"}, 409

    if User.query.filter_by(email=data["email"]).first():
        return {"error": "Email already exists"}, 409

    # Create new user
    new_user = User(username=data["username"], email=data["email"])
    new_user.set_password(data["password"])

    db.session.add(new_user)
    db.session.commit()

    # Generate token
    access_token = create_access_token(identity=new_user.id)

    return {
        "message": "User registered successfully",
        "user": new_user.to_dict(),
        "access_token": access_token,
    }, 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()

    # Validate input
    if not data.get("username") or not data.get("password"):
        return {"error": "Missing username or password"}, 400

    # Find user by username
    user = User.query.filter_by(username=data["username"]).first()

    # Check if user exists and password is correct
    if not user or not user.check_password(data["password"]):
        return {"error": "Invalid username or password"}, 401

    # Generate token
    access_token = create_access_token(identity=user.id)

    return {
        "message": "Login successful",
        "user": user.to_dict(),
        "access_token": access_token,
    }, 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return {"error": "User not found"}, 404

    return user.to_dict(), 200


@auth_bp.route("/me", methods=["PUT"])
@jwt_required()
def update_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)

    if not user:
        return {"error": "User not found"}, 404

    data = request.get_json()

    # Update user information
    if "username" in data and data["username"] != user.username:
        if User.query.filter_by(username=data["username"]).first():
            return {"error": "Username already exists"}, 409
        user.username = data["username"]

    if "email" in data and data["email"] != user.email:
        if User.query.filter_by(email=data["email"]).first():
            return {"error": "Email already exists"}, 409
        user.email = data["email"]

    if "password" in data:
        user.set_password(data["password"])

    db.session.commit()

    return {"message": "Profile updated successfully", "user": user.to_dict()}, 200
