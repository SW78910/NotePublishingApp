import os


class Config:
    CLUSTER_NAME = "LOCAL"
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://username:password@localhost:5432/core_db")
    KINDE_HOST = os.getenv("KINDE_HOST", "https://sophoria.kinde.com")
    KINDE_CLIENT_ID = os.getenv("KINDE_CLIENT_ID", "ac907cdb278e464d84b6192f59c34b8c")
    KINDE_CLIENT_SECRET = os.getenv("KINDE_CLIENT_SECRET", "0bIwdYkRZgLgEVuODl5vbeepK7MYRLqpUCHC36iZdilaxe5E9CdJC")
    KINDE_REDIRECT_URL = os.getenv("KINDE_REDIRECT_URL", "http://localhost:8000/callback")
    KINDE_POST_LOGOUT_REDIRECT_URL = os.getenv("KINDE_POST_LOGOUT_REDIRECT_URL", "http://localhost:8000")
    GRANT_TYPE = os.getenv("GRANT_TYPE", "authorization_code_with_pkce")
    CORE_URL = "0.0.0.0:5000"

