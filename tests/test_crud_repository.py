from contextlib import contextmanager

import pytest

from app.repositories.crud import AlarmRepository, MeasurementRepository, StationRepository


class FakeCursor:
    def __init__(self, rows=None, error=None):
        self.rows = rows or []
        self.error = error
        self.executed = None
        self.params = None
        self.lastrowid = 25
        self.rowcount = 1
        self.closed = False

    def execute(self, query, params=None):
        self.executed = " ".join(query.split())
        self.params = params
        if self.error:
            raise self.error

    def fetchall(self):
        return self.rows

    def fetchone(self):
        return self.rows[0] if self.rows else None

    def close(self):
        self.closed = True


class FakeConnection:
    def __init__(self, cursor):
        self.cursor_instance = cursor
        self.commits = 0
        self.rollbacks = 0

    def cursor(self, dictionary=False):
        return self.cursor_instance

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1


def connection_provider(connection):
    @contextmanager
    def provider():
        yield connection
    return provider


def test_station_list_uses_joined_parameterless_query():
    cursor = FakeCursor(rows=[{"station_id": 1, "station_name": "S1"}])
    connection = FakeConnection(cursor)

    result = StationRepository(connection_provider(connection)).list()

    assert result == [{"station_id": 1, "station_name": "S1"}]
    assert "JOIN locations l" in cursor.executed
    assert cursor.closed is True


def test_measurement_filters_use_parameters():
    cursor = FakeCursor(rows=[])
    connection = FakeConnection(cursor)

    MeasurementRepository(connection_provider(connection)).list(
        sensor_id=7,
        source_type="synthetic",
        start_at="2026-12-13 00:00:00",
        end_at="2026-12-13 23:59:59",
    )

    assert cursor.params == (
        7,
        "synthetic",
        "2026-12-13 00:00:00",
        "2026-12-13 23:59:59",
    )
    assert "%s" in cursor.executed


def test_alarm_status_update_commits():
    cursor = FakeCursor()
    connection = FakeConnection(cursor)

    result = AlarmRepository(connection_provider(connection)).update_status(12, "resolved")

    assert result == 1
    assert cursor.params == ("resolved", 12)
    assert connection.commits == 1
    assert connection.rollbacks == 0
    assert cursor.closed is True


def test_write_error_rolls_back():
    cursor = FakeCursor(error=RuntimeError("test query error"))
    connection = FakeConnection(cursor)

    with pytest.raises(RuntimeError, match="test query error"):
        StationRepository(connection_provider(connection)).create("S2", "S2 adı", 2)

    assert connection.rollbacks == 1
    assert connection.commits == 0
    assert cursor.closed is True
