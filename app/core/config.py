"""Configuration for the Citrus Categorization Engine"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""

    # API Settings
    app_name: str = "Citrus Categorization Engine"
    app_version: str = "1.0.0"
    api_prefix: str = "/api/v1"

    # ML Settings
    ml_model_type: str = "random_forest"  # "logistic_regression" or "random_forest"
    ml_confidence_threshold: float = 0.7
    ml_retrain_threshold: int = 100  # Retrain after N corrections

    # Learning Settings
    learning_enabled: bool = True
    min_samples_per_category: int = 5

    # Duplicate Detection
    duplicate_similarity_threshold: float = 0.85

    # Database
    database_url: str = "sqlite:///./citrus_categorization.db"

    # Model persistence
    model_path: str = "./models/categorizer.joblib"
    vectorizer_path: str = "./models/vectorizer.joblib"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
