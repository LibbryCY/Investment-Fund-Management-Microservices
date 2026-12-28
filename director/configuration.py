from os import environ

class Configuration:
    JWT_SECRET_KEY = environ.get("JWT_SECRET_KEY", "super-secret-key-change-in-production")

    MONGO_HOST     = environ.get("MONGO_HOST", "localhost")
    MONGO_PORT     = int(environ.get("MONGO_PORT", 27017))
    MONGO_USERNAME = environ.get("MONGO_USERNAME", "root")
    MONGO_PASSWORD = environ.get("MONGO_PASSWORD", "example")
    MONGO_DB       = environ.get("MONGO_DB", "investment_fund")

    REDIS_HOST     = environ.get("REDIS_HOST", "localhost")
    REDIS_PORT     = int(environ.get("REDIS_PORT", 6379))

    GANACHE_URL = environ.get("GANACHE_URL", "http://ganache-cli:8545")
