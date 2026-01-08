import os
from typing import List
from dotenv import load_dotenv

load_dotenv()

# Simple configuration without Pydantic Settings
class Settings:
    def __init__(self):
        # Database
        self.DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tutoring.db")
        
        # Server
        self.HOST = os.getenv("HOST", "0.0.0.0")
        self.PORT = int(os.getenv("PORT", "8000"))
        
        # CORS - parse comma-separated string
        cors_str = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:8000")
        self.CORS_ORIGINS = [origin.strip() for origin in cors_str.split(",")]
        
        # Security (optional)
        self.SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
        self.ALGORITHM = os.getenv("ALGORITHM", "HS256")
        self.ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
        
        # Payment (PayFast example - optional)
        self.PAYFAST_MERCHANT_ID = os.getenv("PAYFAST_MERCHANT_ID", "")
        self.PAYFAST_MERCHANT_KEY = os.getenv("PAYFAST_MERCHANT_KEY", "")
        self.PAYFAST_PASSPHRASE = os.getenv("PAYFAST_PASSPHRASE", "")
        self.PAYFAST_SANDBOX = os.getenv("PAYFAST_SANDBOX", "true").lower() == "true"

settings = Settings()
