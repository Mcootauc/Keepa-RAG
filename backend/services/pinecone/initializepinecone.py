# Import the Pinecone library
from pinecone import Pinecone
from dotenv import load_dotenv
import os
import json

load_dotenv()

PINECONE_API_KEY = os.getenv('PINECONE_API_KEY')

pc = Pinecone(api_key=PINECONE_API_KEY)

index_name = "basilboys"
if not pc.has_index(index_name):
    pc.create_index_for_model(
        name=index_name,
        cloud="aws",
        region="us-east-1",
        embed={
            "model":"llama-text-embed-v2",
            "field_map":{
                "text": "chunk_text",
                "brand": "brand",
                "category": "category",
                "current_price": "current_price",
                "features": "features"
            }
        }
    )
    vectordb_instance = pc.Index(index_name)
else:
    vectordb_instance = pc.Index(index_name)


def format_products_for_rag(products):
    formatted_products = []
    
    for product in products:
        # Create a clean text representation instead of JSON string to avoid \ characters in embeddings
        text_content = f"""
        Title: {product.get("title", "")}
        Description: {product.get("description", "")}
        Brand: {product.get("brand", "")}
        Category: {product.get("category", "")}
        Price: ${product.get("current_price", 0)}
        """
        
        # Convert features list to string if it exists
        features = product.get("features", [])
        if isinstance(features, list):
            features_text = ", ".join(features)
        else:
            features_text = features
            
        # Add features to text content
        text_content += f"Features: {features_text}"
        
        formatted_product = {
            "_id": product.get("asin", ""),
            "text": text_content.strip(),
            "brand": product.get("brand", ""),
            "category": product.get("category", ""),
            "current_price": product.get("current_price", 0),
            "features": features_text
        }
        
        formatted_products.append(formatted_product)
    
    return formatted_products




# Example product
product = {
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
        ]
}

formatted_products = format_products_for_rag([product])

vectordb_instance.upsert_records(
    namespace=index_name,
    records=formatted_products
)


# import time
# time.sleep(10)

# View stats for the index
stats = vectordb_instance.describe_index_stats()
print(stats)

# Delete all records from the index
# vectordb_instance.delete(delete_all=True, namespace=index_name)
