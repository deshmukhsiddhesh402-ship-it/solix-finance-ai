from unittest.mock import MagicMock, patch

import pytest

from app.core.config import Settings
from app.core import mongodb


def test_mongodb_is_optional_when_uri_is_empty(monkeypatch):
    monkeypatch.setattr(mongodb.settings, "MONGODB_URI", "")
    assert mongodb.is_mongodb_configured() is False
    with pytest.raises(mongodb.MongoDBNotConfiguredError):
        mongodb.get_mongodb_client()


def test_mongodb_client_is_created_lazily_and_reused(monkeypatch):
    mongodb.close_mongodb_client()
    monkeypatch.setattr(mongodb.settings, "MONGODB_URI", "mongodb+srv://example.invalid/solix")
    monkeypatch.setattr(mongodb.settings, "MONGODB_SERVER_SELECTION_TIMEOUT_MS", 1200)
    fake_client = MagicMock()
    with patch.object(mongodb, "MongoClient", return_value=fake_client) as factory:
        first = mongodb.get_mongodb_client()
        second = mongodb.get_mongodb_client()

    assert first is fake_client
    assert second is fake_client
    factory.assert_called_once_with(
        "mongodb+srv://example.invalid/solix",
        appname="SolixFinanceAI",
        serverSelectionTimeoutMS=1200,
        connectTimeoutMS=1200,
    )
    mongodb.close_mongodb_client()


def test_mongodb_database_uses_configured_database_name(monkeypatch):
    monkeypatch.setattr(mongodb.settings, "MONGODB_URI", "mongodb://localhost:27017")
    fake_client = MagicMock()
    monkeypatch.setattr(mongodb, "_client", fake_client)
    mongodb.get_mongodb_database()
    fake_client.__getitem__.assert_called_once_with(mongodb.settings.MONGODB_DATABASE)
    monkeypatch.setattr(mongodb, "_client", None)


def test_mongodb_settings_reject_invalid_uri():
    with pytest.raises(Exception, match="MONGODB_URI"):
        Settings(MONGODB_URI="https://not-a-mongodb-uri")


def test_mongodb_settings_reject_empty_database_name():
    with pytest.raises(Exception, match="MONGODB_DATABASE"):
        Settings(MONGODB_DATABASE="   ")
