import mysql.connector
import pytest

import app.db as db


class FakeCursor:
    def __init__(self):
        self.closed = False
        self.results = iter(((1,), ("safi_air_quality",)))

    def execute(self, query):
        pass

    def fetchone(self):
        return next(self.results)

    def close(self):
        self.closed = True


class FakeConnection:
    def __init__(self):
        self.cursor_instance = FakeCursor()
        self.closed = False

    def cursor(self):
        return self.cursor_instance

    def close(self):
        self.closed = True


class FakePool:
    def __init__(self, connection):
        self.connection = connection

    def get_connection(self):
        return self.connection


def test_check_db_connection_uses_connection_and_cursor(monkeypatch):
    connection = FakeConnection()
    pool = FakePool(connection)

    monkeypatch.setattr(db, "_pool", pool)

    status = db.check_db_connection()

    assert status["connected"] is True
    assert status["database"] == "safi_air_quality"
    assert connection.cursor_instance.closed is True
    assert connection.closed is True


def test_query_error_returns_connection(monkeypatch):
    connection = FakeConnection()

    def failing_execute(query):
        raise mysql.connector.ProgrammingError("internal test query error")

    connection.cursor_instance.execute = failing_execute
    monkeypatch.setattr(db, "_pool", FakePool(connection))

    with pytest.raises(db.DatabaseConnectionError):
        with db.get_db_connection() as pooled_connection:
            pooled_connection.cursor().execute("SELECT broken")

    assert connection.closed is True


def test_missing_configuration_has_safe_error(monkeypatch):
    monkeypatch.setattr(db, "_pool", None)

    for name in db._REQUIRED_SETTINGS:
        monkeypatch.delenv(name, raising=False)

    status = db.check_db_connection()

    assert status["connected"] is False
    assert "Eksik MySQL ortam değişkenleri" in status["message"]
