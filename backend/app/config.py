"""
Centralized app configuration.
Reads values from environment variables / .env file.
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Gemini API key — get a free one at https://aistudio.google.com/app/apikey
    google_api_key: str = ""

    # MongoDB connection string — local default, override in .env for Atlas
    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "job_app_assistant"

    # Which Gemini model to use — flash is fastest/cheapest, good for this use case
    gemini_model: str = "gemini-1.5-flash"

    # Allow requests from the React dev server
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    class Config:
        env_file = ".env"


settings = Settings()
