"""Core application configuration and settings."""

import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable fallbacks."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # General App Config
    APP_NAME: str = "Moolya AI"
    APP_ENV: str = "development"
    DEBUG: bool = False
    PORT: int = 8000
    HOST: str = "0.0.0.0"
    FRONTEND_ORIGINS: str = "http://localhost:3000"

    # Gemini AI Config
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-2.5-flash"
    GEMINI_TEMPERATURE: float = 0.1

    # Gnani Voice Services Config
    GNANI_API_KEY_ID: Optional[str] = None
    GNANI_STT_MODEL: str = "prisma-v3.0"
    GNANI_TTS_MODEL: str = "timbre-v3.0"
    GNANI_TTS_VOICE: str = "Shivani"
    GNANI_STT_ENDPOINT: str = "https://api.vachana.ai/stt/v3"
    GNANI_TTS_ENDPOINT: str = "https://api.vachana.ai/api/v1/tts/inference"

    # Marketplace Discovery Providers
    SERPAPI_API_KEY: Optional[str] = None
    SERPAPI_ENDPOINT: str = "https://serpapi.com/search"

    AMAZON_CLIENT_ID: Optional[str] = None
    AMAZON_CLIENT_SECRET: Optional[str] = None
    AMAZON_PARTNER_TAG: Optional[str] = None
    AMAZON_MARKETPLACE: str = "www.amazon.in"

    FLIPKART_AFFILIATE_ID: Optional[str] = None
    FLIPKART_AFFILIATE_TOKEN: Optional[str] = None

    MEESHO_PROVIDER_ENABLED: bool = False
    MEESHO_PROVIDER_API_KEY: Optional[str] = None

    PROVIDER_TIMEOUT_SECONDS: float = 8.0
    PROVIDER_MAX_RETRIES: int = 2

    # Safe Redirection Allowed Domains
    ALLOWED_REDIRECT_DOMAINS: list[str] = [
        "amazon.in",
        "www.amazon.in",
        "flipkart.com",
        "www.flipkart.com",
        "meesho.com",
        "www.meesho.com",
        "google.com",
        "www.google.com",
        "shopping.google.com",
        "demo-retailer.example.com",
        "partner-retailer.example.com",
    ]

    # Database Config
    DATABASE_URL: str = "postgresql+psycopg://postgres:postgres@localhost:5432/moolya_db"
    # Fallback SQLite DB for local dev or testing when PostgreSQL is not configured
    DATABASE_URL_SQLITE: str = "sqlite+aiosqlite:///./moolya.db"
    USE_SQLITE_FALLBACK: bool = True
    DB_POOL_SIZE: int = 5
    DB_MAX_OVERFLOW: int = 10

    # Provider Config
    ENABLED_PROVIDERS: list[str] = ["demo_marketplace"]
    DEMO_PROVIDER_LATENCY_MS: int = 0
    ENABLE_AFFILIATE_TAGS: bool = False

    # Intelligence & Scoring Weights
    PRICE_DECIMAL_PLACES: int = 2
    FUZZY_MATCH_THRESHOLD: float = 85.0


settings = Settings()
