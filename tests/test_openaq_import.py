from contextlib import contextmanager
from datetime import datetime

from app import create_app
from app.db import DatabaseConnectionError
import app.services.data_importer as data_importer_module
from app.services.data_importer import DataImporter
from app.services.openaq_client import OpenAQClient


class DisabledClient(OpenAQClient):
    def __init__(self):
        super().__init__(api_key="")


class OpenAQV3Client:
    def is_configured(self):
        return True

    def get_location_latest(self, location_id):
        return {
            "results": [{
                "datetime": {"utc": "2026-12-13T10:00:00Z", "local": "2026-12-13T10:00:00+00:00"},
                "value": 12.5,
                "coordinates": {"latitude": 41.0, "longitude": 29.0},
                "sensorsId": 3919,
                "locationsId": location_id,
            }]
        }

    def get_location_sensors(self, location_id):
        return {"results": [{
            "id": 3919,
            "name": "pm25 µg/m³",
            "parameter": {"name": "pm25", "units": "µg/m³", "displayName": "PM2.5"},
        }]}


class ImportCursor:
    def __init__(self):
        self.query = ""
        self.params = ()
        self.rowcount = 1
        self.closed = False
        self.selected = None
        self.writes = []

    def execute(self, query, params=()):
        self.query = " ".join(query.split())
        self.params = params
        if self.query.startswith("SELECT location_id"):
            self.selected = {"location_id": 11}
        elif self.query.startswith("SELECT station_id"):
            self.selected = {"station_id": 22}
        elif self.query.startswith("SELECT pollutant_id"):
            self.selected = {"pollutant_id": 33}
        elif self.query.startswith("SELECT sensor_id"):
            self.selected = {"sensor_id": 44}
        else:
            self.writes.append((self.query, params))

    def fetchone(self):
        return self.selected

    def close(self):
        self.closed = True


class ImportConnection:
    def __init__(self):
        self.cursor_instance = ImportCursor()
        self.commits = 0
        self.rollbacks = 0

    def cursor(self, dictionary=False):
        return self.cursor_instance

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1


def test_importer_returns_disabled_without_api_key():
    importer = DataImporter(DisabledClient())

    result = importer.import_location_latest({"id": 1, "name": "Test"})

    assert result["status"] == "disabled"
    assert result["record_count"] == 0


def test_api_import_is_disabled_without_key(monkeypatch):
    monkeypatch.setattr("app.routes.api.OpenAQClient", DisabledClient)
    app = create_app({"TESTING": True})
    client = app.test_client()

    response = client.post("/api/import/openaq/1")

    assert response.status_code == 200
    assert response.get_json()["data"]["status"] == "disabled"


def test_api_alarm_status_validation():
    app = create_app({"TESTING": True})
    client = app.test_client()

    response = client.patch("/api/alarms/1/status", json={"status": "deleted"})

    assert response.status_code == 400
    assert response.get_json()["success"] is False


def test_api_alarm_status_missing_alarm_returns_not_found(monkeypatch):
    class MissingAlarmService:
        def get_alarm(self, alarm_id):
            return None

    monkeypatch.setattr("app.routes.api.service", MissingAlarmService())
    client = create_app({"TESTING": True}).test_client()

    response = client.patch("/api/alarms/999/status", json={"status": "resolved"})

    assert response.status_code == 404
    assert response.get_json()["success"] is False


def test_api_patch_without_fields_returns_bad_request():
    client = create_app({"TESTING": True}).test_client()

    response = client.patch("/api/stations/1", json={})

    assert response.status_code == 400
    assert response.get_json()["success"] is False


def test_api_database_failure_returns_safe_json(monkeypatch):
    class FailedService:
        def list_stations(self):
            raise DatabaseConnectionError("MySQL bağlantısı oluşturulamadı.")

    monkeypatch.setattr("app.routes.api.service", FailedService())
    client = create_app({"TESTING": True}).test_client()

    response = client.get("/api/stations")

    assert response.status_code == 503
    assert response.is_json
    assert response.get_json() == {
        "success": False,
        "error": "MySQL bağlantısı oluşturulamadı.",
    }


def test_importer_maps_official_openaq_v3_fields(monkeypatch):
    connections = []

    @contextmanager
    def fake_connection():
        connection = ImportConnection()
        connections.append(connection)
        yield connection

    monkeypatch.setattr(data_importer_module, "get_db_connection", fake_connection)
    importer = DataImporter(OpenAQV3Client())

    result = importer.import_location_latest({
        "id": 2178,
        "name": "Del Norte",
        "locality": "Albuquerque",
        "country": {"name": "United States", "code": "US"},
        "coordinates": {"latitude": 35.1353, "longitude": -106.584702},
    })

    assert result == {"status": "success", "record_count": 1, "skipped_count": 0}
    writes = [entry for connection in connections for entry in connection.cursor_instance.writes]
    pollutant_write = next(entry for entry in writes if entry[0].startswith("INSERT IGNORE INTO pollutants"))
    measurement_write = next(entry for entry in writes if entry[0].startswith("INSERT IGNORE INTO measurements"))
    assert pollutant_write[1] == ("PM2.5", "PM2.5", "µg/m³")
    assert measurement_write[1][0:2] == (44, datetime(2026, 12, 13, 10, 0))
    assert str(measurement_write[1][2]) == "12.5"
    assert measurement_write[1][3] == "µg/m³"
    assert measurement_write[1][4].startswith("openaq://location/2178/sensor/3919/utc/")
