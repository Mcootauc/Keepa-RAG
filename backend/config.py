import os

import os, dotenv
dotenv.load_dotenv()

RAW_DIR       = "data"
SQLITE_PATH   = "keepa.sqlite"
PINECONE_IDX  = "keepaproducts"
EMB_MODEL     = "sentence-transformers/all-MiniLM-L6-v2"  # fast 384‑dim
BATCH_SZ      = 256


class Config:
    # Flask configuration
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key")
    DEBUG = os.environ.get("FLASK_DEBUG", "True").lower() == "true"

    # Database configuration
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URI", "sqlite:///basilboys.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT configuration
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "dev-jwt-secret")
    JWT_ACCESS_TOKEN_EXPIRES = 3600  # 1 hour

    # Keepa API configuration
    KEEPA_API_KEY = os.environ.get("KEEPA_API_KEY", "")

    # RAG Model configuration
    MODEL_URI = os.environ.get("MODEL_URI", "http://localhost:8000")

    # Chat configuration
    MAX_HISTORY_LENGTH = int(os.environ.get("MAX_HISTORY_LENGTH", 10))
