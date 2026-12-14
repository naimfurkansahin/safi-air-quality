import pytest

from app.services.crud import CrudService


class FakeRepository:
    def __init__(self):
        self.calls = []

    def create(self, *args):
        self.calls.append(("create", args))
        return 101

    def list(self, *args):
        self.calls.append(("list", args))
        return [{"id": 1}]

    def get(self, *args):
        self.calls.append(("get", args))
        return {"id": args[0]}

    def update(self, *args):
        self.calls.append(("update", args))
        return 1

    def update_status(self, *args):
        self.calls.append(("update_status", args))
        return 1


def make_service():
    stations = FakeRepository()
    sensors = FakeRepository()
    measurements = FakeRepository()
    alarms = FakeRepository()
    return CrudService(stations, sensors, measurements, alarms), stations, sensors, measurements, alarms


def test_station_crud_service_methods():
    service, stations, _, _, _ = make_service()

    assert service.create_station("S1", "İstasyon", 1) == 101
    assert service.list_stations() == [{"id": 1}]
    assert service.get_station(5)["id"] == 5
    assert service.update_station(5, station_name="Yeni") == 1

    assert stations.calls[0][0] == "create"


def test_measurement_validation_and_parameter_values():
    service, _, _, measurements, _ = make_service()

    inserted_id = service.create_measurement(
        sensor_id=7,
        measured_at="2026-12-13 10:00:00",
        measurement_value="12.50",
        unit="ug/m3",
        source_identifier="TEST://1",
        source_type="synthetic",
    )

    assert inserted_id == 101
    assert str(measurements.calls[0][1][2]) == "12.50"


def test_negative_measurement_is_rejected():
    service, _, _, _, _ = make_service()

    with pytest.raises(ValueError, match="negatif"):
        service.create_measurement(
            sensor_id=1,
            measured_at="2026-12-13 10:00:00",
            measurement_value=-1,
            unit="ug/m3",
            source_identifier="TEST://negative",
        )


@pytest.mark.parametrize("value", ["NaN", "Infinity", "-Infinity"])
def test_non_finite_measurement_is_rejected(value):
    service, _, _, _, _ = make_service()

    with pytest.raises(ValueError, match="sonlu"):
        service.create_measurement(
            sensor_id=1,
            measured_at="2026-12-13 10:00:00",
            measurement_value=value,
            unit="ug/m3",
            source_identifier=f"TEST://{value}",
        )


def test_alarm_status_validation_and_update():
    service, _, _, _, alarms = make_service()

    assert service.update_alarm_status(3, "resolved") == 1
    assert alarms.calls[0] == ("update_status", (3, "resolved"))

    with pytest.raises(ValueError, match="Geçersiz alarm durumu"):
        service.update_alarm_status(3, "deleted")
