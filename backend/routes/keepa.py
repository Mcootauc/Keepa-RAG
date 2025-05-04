import json
from datetime import datetime

from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import jwt_required

from models import KeepaProduct, db
from services.keepa_service import get_product_details, refresh_product, search_products

keepa_bp = Blueprint("keepa", __name__)


@keepa_bp.route("/search", methods=["GET"])
@jwt_required()
def search():
    query = request.args.get("q", "")
    category = request.args.get("category", "")
    limit = request.args.get("limit", 10, type=int)

    if not query:
        return {"error": "Search query is required"}, 400

    # First check our database for cached results
    if category:
        db_products = (
            KeepaProduct.query.filter(
                (KeepaProduct.title.ilike(f"%{query}%"))
                & (KeepaProduct.category.ilike(f"%{category}%"))
            )
            .limit(limit)
            .all()
        )
    else:
        db_products = (
            KeepaProduct.query.filter(KeepaProduct.title.ilike(f"%{query}%"))
            .limit(limit)
            .all()
        )

    # If we have enough results, return them
    if len(db_products) >= limit:
        return jsonify([product.to_dict() for product in db_products]), 200

    # Otherwise, search Keepa API
    try:
        keepa_results = search_products(query, category, limit)

        # Store new products in database
        for result in keepa_results:
            # Skip if we already have this product
            if KeepaProduct.query.filter_by(asin=result["asin"]).first():
                continue

            new_product = KeepaProduct(
                asin=result["asin"],
                title=result["title"],
                description=result.get("description", ""),
                brand=result.get("brand", ""),
                category=result.get("category", ""),
                current_price=result.get("current_price"),
                price_history=json.dumps(result.get("price_history", [])),
                features=json.dumps(result.get("features", [])),
            )
            db.session.add(new_product)

        db.session.commit()

        # Return combined results
        all_products = db_products + [
            product
            for product in keepa_results
            if not any(db_prod.asin == product["asin"] for db_prod in db_products)
        ]
        return (
            jsonify(
                [
                    p.to_dict() if hasattr(p, "to_dict") else p
                    for p in all_products[:limit]
                ]
            ),
            200,
        )

    except Exception as e:
        return {"error": f"Error searching Keepa API: {str(e)}"}, 500


@keepa_bp.route("/product/<asin>", methods=["GET"])
@jwt_required()
def get_product(asin):
    # Check if product exists in database
    product = KeepaProduct.query.filter_by(asin=asin).first()

    # If it exists and is recent (less than 24 hours old), return it
    if product and (datetime.utcnow() - product.last_updated).total_seconds() < 86400:
        return jsonify(product.to_dict()), 200

    # Otherwise, fetch from Keepa API
    try:
        product_data = get_product_details(asin)

        if not product:
            # Create new product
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
        else:
            # Update existing product
            product.title = product_data["title"]
            product.description = product_data.get("description", "")
            product.brand = product_data.get("brand", "")
            product.category = product_data.get("category", "")
            product.current_price = product_data.get("current_price")
            product.price_history = json.dumps(product_data.get("price_history", []))
            product.features = json.dumps(product_data.get("features", []))
            product.last_updated = datetime.utcnow()

        db.session.commit()

        return jsonify(product.to_dict()), 200

    except Exception as e:
        # If product exists but we failed to refresh, return the existing data
        if product:
            return jsonify(product.to_dict()), 200
        return {"error": f"Error fetching product from Keepa API: {str(e)}"}, 500


@keepa_bp.route("/product/<asin>/refresh", methods=["POST"])
@jwt_required()
def refresh_product_data(asin):
    try:
        product_data = refresh_product(asin)

        # Find or create product in database
        product = KeepaProduct.query.filter_by(asin=asin).first()

        if not product:
            # Create new product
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
        else:
            # Update existing product
            product.title = product_data["title"]
            product.description = product_data.get("description", "")
            product.brand = product_data.get("brand", "")
            product.category = product_data.get("category", "")
            product.current_price = product_data.get("current_price")
            product.price_history = json.dumps(product_data.get("price_history", []))
            product.features = json.dumps(product_data.get("features", []))
            product.last_updated = datetime.utcnow()

        db.session.commit()

        return jsonify(product.to_dict()), 200

    except Exception as e:
        return {"error": f"Error refreshing product data: {str(e)}"}, 500
