import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv('SECRET_KEY')
DATABASE_URL = os.getenv('DATABASE_URL')
FRONT_END_FULL_URL = os.getenv('FRONT_END_FULL_URL')
EMAIL_API_KEY = os.getenv('EMAIL_API_KEY')
