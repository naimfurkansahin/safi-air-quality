"""İstasyon, sensör, ölçüm ve alarm veri işlemleri."""

from app.db import get_db_connection


class BaseRepository:
    def __init__(self, connection_provider=get_db_connection):
        self.connection_provider = connection_provider

    def _fetch_all(self, query, params=None):
        with self.connection_provider() as connection:
            cursor = connection.cursor(dictionary=True)
            try:
                cursor.execute(query, params or ())
                return cursor.fetchall()
            finally:
                cursor.close()

    def _fetch_one(self, query, params=None):
        with self.connection_provider() as connection:
            cursor = connection.cursor(dictionary=True)
            try:
                cursor.execute(query, params or ())
                return cursor.fetchone()
            finally:
                cursor.close()

    def _execute_write(self, query, params=None):
        with self.connection_provider() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute(query, params or ())
                connection.commit()
                if query.lstrip().upper().startswith("INSERT"):
                    return cursor.lastrowid
                return cursor.rowcount
            except Exception:
                connection.rollback()
                raise
            finally:
                cursor.close()


class StationRepository(BaseRepository):
    def create(self, external_station_id, station_name, location_id):
        return self._execute_write(
            "INSERT INTO stations (external_station_id, station_name, location_id) VALUES (%s, %s, %s)",
            (external_station_id, station_name, location_id),
        )

    def list(self):
        return self._fetch_all(
            """
            SELECT s.station_id, s.external_station_id, s.station_name,
                   l.location_id, l.city, l.country, l.latitude, l.longitude
            FROM stations s
            JOIN locations l ON l.location_id = s.location_id
            ORDER BY s.station_name, s.station_id
            """
        )

    def get(self, station_id):
        return self._fetch_one(
            """
            SELECT s.station_id, s.external_station_id, s.station_name,
                   l.location_id, l.city, l.country, l.latitude, l.longitude
            FROM stations s
            JOIN locations l ON l.location_id = s.location_id
            WHERE s.station_id = %s
            """,
            (station_id,),
        )

    def update(self, station_id, station_name=None, location_id=None):
        fields = []
        params = []
        if station_name is not None:
            fields.append("station_name = %s")
            params.append(station_name)
        if location_id is not None:
            fields.append("location_id = %s")
            params.append(location_id)
        if not fields:
            return False
        params.append(station_id)
        rows = self._execute_write(
            f"UPDATE stations SET {', '.join(fields)} WHERE station_id = %s",
            tuple(params),
        )
        return rows


class SensorRepository(BaseRepository):
    def create(self, station_id, pollutant_id, external_sensor_id=None):
        return self._execute_write(
            "INSERT INTO sensors (station_id, pollutant_id, external_sensor_id) VALUES (%s, %s, %s)",
            (station_id, pollutant_id, external_sensor_id),
        )

    def list(self, station_id=None, pollutant_id=None):
        query = """
            SELECT sn.sensor_id, sn.external_sensor_id,
                   sn.station_id, s.external_station_id, s.station_name,
                   sn.pollutant_id, p.pollutant_code, p.pollutant_name, p.default_unit
            FROM sensors sn
            JOIN stations s ON s.station_id = sn.station_id
            JOIN pollutants p ON p.pollutant_id = sn.pollutant_id
        """
        filters = []
        params = []
        if station_id is not None:
            filters.append("sn.station_id = %s")
            params.append(station_id)
        if pollutant_id is not None:
            filters.append("sn.pollutant_id = %s")
            params.append(pollutant_id)
        if filters:
            query += " WHERE " + " AND ".join(filters)
        query += " ORDER BY s.station_name, p.pollutant_code, sn.sensor_id"
        return self._fetch_all(query, tuple(params))

    def get(self, sensor_id):
        return self._fetch_one(
            """
            SELECT sn.sensor_id, sn.external_sensor_id,
                   sn.station_id, s.external_station_id, s.station_name,
                   sn.pollutant_id, p.pollutant_code, p.pollutant_name, p.default_unit
            FROM sensors sn
            JOIN stations s ON s.station_id = sn.station_id
            JOIN pollutants p ON p.pollutant_id = sn.pollutant_id
            WHERE sn.sensor_id = %s
            """,
            (sensor_id,),
        )

    def update(self, sensor_id, external_sensor_id=None):
        if external_sensor_id is None:
            return False
        return self._execute_write(
            "UPDATE sensors SET external_sensor_id = %s WHERE sensor_id = %s",
            (external_sensor_id, sensor_id),
        )


class MeasurementRepository(BaseRepository):
    def create(self, sensor_id, measured_at, measurement_value, unit, source_identifier, source_type="openaq"):
        return self._execute_write(
            """
            INSERT INTO measurements
                (sensor_id, measured_at, measurement_value, unit, source_identifier, source_type)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (sensor_id, measured_at, measurement_value, unit, source_identifier, source_type),
        )

    def list(self, sensor_id=None, source_type=None, start_at=None, end_at=None):
        query = """
            SELECT m.measurement_id, m.sensor_id, m.measured_at,
                   m.measurement_value, m.unit, m.source_identifier,
                   m.source_type, m.inserted_at
            FROM measurements m
        """
        filters = []
        params = []
        if sensor_id is not None:
            filters.append("m.sensor_id = %s")
            params.append(sensor_id)
        if source_type is not None:
            filters.append("m.source_type = %s")
            params.append(source_type)
        if start_at is not None:
            filters.append("m.measured_at >= %s")
            params.append(start_at)
        if end_at is not None:
            filters.append("m.measured_at <= %s")
            params.append(end_at)
        if filters:
            query += " WHERE " + " AND ".join(filters)
        query += " ORDER BY m.measured_at DESC, m.measurement_id DESC"
        return self._fetch_all(query, tuple(params))

    def get(self, measurement_id):
        return self._fetch_one(
            """
            SELECT m.measurement_id, m.sensor_id, m.measured_at,
                   m.measurement_value, m.unit, m.source_identifier,
                   m.source_type, m.inserted_at
            FROM measurements m
            WHERE m.measurement_id = %s
            """,
            (measurement_id,),
        )

    def update(self, measurement_id, measurement_value=None, unit=None, measured_at=None):
        fields = []
        params = []
        if measurement_value is not None:
            fields.append("measurement_value = %s")
            params.append(measurement_value)
        if unit is not None:
            fields.append("unit = %s")
            params.append(unit)
        if measured_at is not None:
            fields.append("measured_at = %s")
            params.append(measured_at)
        if not fields:
            return False
        params.append(measurement_id)
        return self._execute_write(
            f"UPDATE measurements SET {', '.join(fields)} WHERE measurement_id = %s",
            tuple(params),
        )


class AlarmRepository(BaseRepository):
    def list(self, status=None):
        query = """
            SELECT a.alarm_id, a.measurement_id, a.rule_id, a.created_at, a.status,
                   m.sensor_id, m.measured_at, m.measurement_value, m.unit
            FROM alarms a
            JOIN measurements m ON m.measurement_id = a.measurement_id
        """
        params = ()
        if status is not None:
            query += " WHERE a.status = %s"
            params = (status,)
        query += " ORDER BY a.created_at DESC, a.alarm_id DESC"
        return self._fetch_all(query, params)

    def get(self, alarm_id):
        return self._fetch_one(
            """
            SELECT a.alarm_id, a.measurement_id, a.rule_id, a.created_at, a.status,
                   m.sensor_id, m.measured_at, m.measurement_value, m.unit
            FROM alarms a
            JOIN measurements m ON m.measurement_id = a.measurement_id
            WHERE a.alarm_id = %s
            """,
            (alarm_id,),
        )

    def update_status(self, alarm_id, status):
        return self._execute_write(
            "UPDATE alarms SET status = %s WHERE alarm_id = %s",
            (status, alarm_id),
        )
