"""İstasyon, sensör, ölçüm ve alarm için iş katmanı."""

from decimal import Decimal, InvalidOperation

from app.repositories import (
    AlarmRepository,
    MeasurementRepository,
    SensorRepository,
    StationRepository,
)


class CrudService:
    def __init__(
        self,
        stations=None,
        sensors=None,
        measurements=None,
        alarms=None,
    ):
        self.stations = stations or StationRepository()
        self.sensors = sensors or SensorRepository()
        self.measurements = measurements or MeasurementRepository()
        self.alarms = alarms or AlarmRepository()

    def create_station(self, external_station_id, station_name, location_id):
        if not external_station_id or not station_name or location_id is None:
            raise ValueError("İstasyon kimliği, adı ve konum gereklidir.")
        return self.stations.create(external_station_id, station_name, location_id)

    def list_stations(self):
        return self.stations.list()

    def get_station(self, station_id):
        return self.stations.get(station_id)

    def update_station(self, station_id, station_name=None, location_id=None):
        return self.stations.update(station_id, station_name, location_id)

    def create_sensor(self, station_id, pollutant_id, external_sensor_id=None):
        if station_id is None or pollutant_id is None:
            raise ValueError("Sensör istasyonu ve kirleticisi gereklidir.")
        return self.sensors.create(station_id, pollutant_id, external_sensor_id)

    def list_sensors(self, station_id=None, pollutant_id=None):
        return self.sensors.list(station_id, pollutant_id)

    def get_sensor(self, sensor_id):
        return self.sensors.get(sensor_id)

    def update_sensor(self, sensor_id, external_sensor_id=None):
        return self.sensors.update(sensor_id, external_sensor_id)

    def create_measurement(
        self,
        sensor_id,
        measured_at,
        measurement_value,
        unit,
        source_identifier,
        source_type="openaq",
    ):
        if sensor_id is None or measured_at is None or unit is None or not source_identifier:
            raise ValueError("Sensör, ölçüm zamanı, birim ve kaynak kimliği gereklidir.")
        if source_type not in ("openaq", "synthetic"):
            raise ValueError("Geçersiz ölçüm kaynak türü.")
        try:
            value = Decimal(str(measurement_value))
        except (InvalidOperation, ValueError, TypeError):
            raise ValueError("Ölçüm değeri sayısal olmalıdır.")
        if not value.is_finite():
            raise ValueError("Ölçüm değeri sonlu bir sayı olmalıdır.")
        if value < 0:
            raise ValueError("Ölçüm değeri negatif olamaz.")
        return self.measurements.create(
            sensor_id,
            measured_at,
            value,
            unit,
            source_identifier,
            source_type,
        )

    def list_measurements(self, sensor_id=None, source_type=None, start_at=None, end_at=None):
        return self.measurements.list(sensor_id, source_type, start_at, end_at)

    def get_measurement(self, measurement_id):
        return self.measurements.get(measurement_id)

    def update_measurement(self, measurement_id, measurement_value=None, unit=None, measured_at=None):
        if measurement_value is not None:
            try:
                measurement_value = Decimal(str(measurement_value))
            except (InvalidOperation, ValueError, TypeError):
                raise ValueError("Ölçüm değeri sayısal olmalıdır.")
            if not measurement_value.is_finite():
                raise ValueError("Ölçüm değeri sonlu bir sayı olmalıdır.")
            if measurement_value < 0:
                raise ValueError("Ölçüm değeri negatif olamaz.")
        return self.measurements.update(measurement_id, measurement_value, unit, measured_at)

    def list_alarms(self, status=None):
        if status is not None and status not in ("active", "acknowledged", "resolved"):
            raise ValueError("Geçersiz alarm durumu.")
        return self.alarms.list(status)

    def get_alarm(self, alarm_id):
        return self.alarms.get(alarm_id)

    def update_alarm_status(self, alarm_id, status):
        if status not in ("active", "acknowledged", "resolved"):
            raise ValueError("Geçersiz alarm durumu.")
        return self.alarms.update_status(alarm_id, status)
