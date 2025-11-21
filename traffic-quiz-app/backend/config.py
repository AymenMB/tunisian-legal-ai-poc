"""
Configuration settings for the application
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # API
    PROJECT_NAME: str = "Traffic Quiz API"
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str
    SUPABASE_URL: str
    SUPABASE_KEY: str
    SUPABASE_JWT_SECRET: str
    
    # Gemini AI
    GOOGLE_API_KEY: str
    EMBEDDING_MODEL: str = "models/text-embedding-004"
    CHAT_MODEL: str = "models/gemini-flash-lite-latest"
    EMBEDDING_DIMENSION: int = 768
    
    # Qdrant
    QDRANT_URL: str
    QDRANT_API_KEY: str
    COLLECTION_NAME: str = "tunisia_traffic_law"
    
    # JWT Authentication
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Quiz Settings
    DEFAULT_QUESTIONS_PER_QUIZ: int = 5
    XP_PER_CORRECT_ANSWER: int = 10
    XP_BONUS_STREAK: int = 5  # Bonus for 5+ correct streak
    XP_BONUS_SPEED: int = 3   # Bonus for answers < 10 seconds
    XP_PER_LEVEL: int = 100   # XP needed to level up
    
    # Categories
    CATEGORIES: dict = {
        "traffic_violation": {
            "name_ar": "المخالفات المرورية",
            "name_en": "Traffic Violations",
            "description": "المخالفات البسيطة والغرامات المالية"
        },
        "felony": {
            "name_ar": "الجنح والجنايات",
            "name_en": "Felonies",
            "description": "الجرائم المرورية الخطيرة"
        },
        "license_suspension": {
            "name_ar": "سحب رخصة السياقة",
            "name_en": "License Suspension",
            "description": "حالات سحب وتعليق الرخصة"
        },
        "road_property_crime": {
            "name_ar": "جرائم الملك العام",
            "name_en": "Road Property Crimes",
            "description": "الاعتداء على الطرقات"
        }
    }
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
