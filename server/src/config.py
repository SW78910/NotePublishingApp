"""This file manages config throughout the application."""
import os
from dotenv import load_dotenv

load_dotenv()

# Core Config
SECRET_KEY = os.getenv('SECRET_KEY')  # For JWTManager
DATABASE_URL = os.getenv('DATABASE_URL')
PRODUCTION = os.getenv("PRODUCTION")

# Emails
FRONT_END_FULL_URL = os.getenv('FRONT_END_FULL_URL')
EMAIL_API_KEY = os.getenv('EMAIL_API_KEY')
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
EMAIL_RATE_LIMIT = os.getenv("EMAIL_RATE_LIMIT")
EMAIL_REDIS_PORT = os.getenv("EMAIL_REDIS_PORT")
EMAIL_REDIS_URL = os.getenv("EMAIL_REDIS_URL")
