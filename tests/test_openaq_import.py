from app import create_app
from app.services.data_importer import DataImporter
from app.services.openaq_client import OpenAQClient


class DisabledClient(OpenAQClient):
    def __init__(self):
        super().__init__(api_key="")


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
