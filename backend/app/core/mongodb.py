"""Optional MongoDB Atlas connection for non-ledger application data.

PostgreSQL remains the system of record for accounting transactions and balances.
This module is deliberately lazy: importing the app never opens a network connection.
"""
from pymongo import MongoClient
from pymongo.database import Database

from app.core.config import settings


class MongoDBNotConfiguredError(RuntimeError):
    """Raised when a MongoDB operation is requested without an Atlas URI."""


_client: MongoClient | None = None


def is_mongodb_configured() -> bool:
    """Return whether an Atlas connection URI has been configured."""
    return bool(settings.MONGODB_URI.strip())


def get_mongodb_client() -> MongoClient:
    """Return a lazily initialized MongoDB client with bounded connection waits."""
    global _client
    if not is_mongodb_configured():
        raise MongoDBNotConfiguredError("MongoDB is not configured.")
    if _client is None:
        _client = MongoClient(
            settings.MONGODB_URI,
            appname="SolixFinanceAI",
            serverSelectionTimeoutMS=settings.MONGODB_SERVER_SELECTION_TIMEOUT_MS,
            connectTimeoutMS=settings.MONGODB_SERVER_SELECTION_TIMEOUT_MS,
        )
    return _client


def get_mongodb_database() -> Database:
    """Return the configured application database without creating collections."""
    return get_mongodb_client()[settings.MONGODB_DATABASE]


def ping_mongodb() -> bool:
    """Verify Atlas connectivity. Returns True only when the ping succeeds."""
    get_mongodb_client().admin.command("ping")
    return True


def close_mongodb_client() -> None:
    """Close the shared client; safe to call repeatedly."""
    global _client
    if _client is not None:
        _client.close()
        _client = None
