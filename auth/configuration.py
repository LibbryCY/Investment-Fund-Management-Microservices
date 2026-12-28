from datetime import timedelta
from os import environ

class Configuration:
    SQLALCHEMY_DATABASE_URI  = environ.get("DATABASE_URL", "sqlite:///user.db")
    JWT_SECRET_KEY           = environ.get("JWT_SECRET_KEY", "super-secret-key-change-in-production")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
   