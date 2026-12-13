"""OpenAQ verilerini mevcut SÂFÎ şemasına aktaran servis."""

from datetime import datetime, timezone

from app.db import get_db_connection
from app.services.openaq_client import OpenAQClient, OpenAQError


class DataImportError(RuntimeError):
    pass


class DataImporter:
    def __init__(self, client=None):
        self.client = client or OpenAQClient()

    def _log_import(self, status, record_count=0, error_details=None):
        try:
            with get_db_connection() as connection:
                cursor = connection.cursor()
                try:
                    cursor.execute(
                        """
                        INSERT INTO data_import_logs
                            (source, started_at, ended_at, status, record_count, error_details)
                        VALUES ('openaq', UTC_TIMESTAMP(3), UTC_TIMESTAMP(3), %s, %s, %s)
                        """,
                        (status, record_count, error_details),
                    )
                    connection.commit()
                finally:
                    cursor.close()
        except Exception:
            # Aktarım sonucu loglanamazsa işlemi gizli detay vermeden bildir.
            return

    def import_location(self, location_data):
        location_id = location_data.get("id")
        name = location_data.get("name") or f"OpenAQ Location {location_id}"
        coords = location_data.get("coordinates") or {}
        latitude = coords.get("latitude")
        longitude = coords.get("longitude")
        country = location_data.get("country")
        if isinstance(country, dict):
            country = country.get("name") or country.get("code")
        country = country or "Unknown"
        city = location_data.get("locality") or location_data.get("city") or name

        if location_id is None:
            raise DataImportError("OpenAQ konumu geçerli bir kimlik içermiyor.")

        with get_db_connection() as connection:
            cursor = connection.cursor(dictionary=True)
            try:
                cursor.execute(
                    """
                    INSERT IGNORE INTO locations
                        (city, country, latitude, longitude)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (str(city)[:100], str(country)[:100], latitude, longitude),
                )
                cursor.execute(
                    """
                    SELECT location_id FROM locations
                    WHERE city = %s AND country = %s AND latitude <=> %s AND longitude <=> %s
                    LIMIT 1
                    """,
                    (str(city)[:100], str(country)[:100], latitude, longitude),
                )
                row = cursor.fetchone()
                if not row:
                    raise DataImportError("OpenAQ konumu veritabanına aktarılamadı.")

                local_location_id = row["location_id"]
                cursor.execute(
                    """
                    INSERT IGNORE INTO stations
                        (external_station_id, station_name, location_id)
                    VALUES (%s, %s, %s)
                    """,
                    (f"openaq-{location_id}", str(name)[:200], local_location_id),
                )
                cursor.execute(
                    "SELECT station_id FROM stations WHERE external_station_id = %s",
                    (f"openaq-{location_id}",),
                )
                station_row = cursor.fetchone()
                connection.commit()
                return local_location_id, station_row["station_id"]
            except DataImportError:
                connection.rollback()
                raise
            except Exception:
                connection.rollback()
                raise DataImportError("OpenAQ konumu/istasyonu aktarılırken hata oluştu.")
            finally:
                cursor.close()

    def import_location_latest(self, location_data):
        if not self.client.is_configured():
            return {"status": "disabled", "record_count": 0, "message": "OpenAQ anahtarı ayarlanmadı."}

        location_id = location_data.get("id")
        if location_id is None:
            raise DataImportError("OpenAQ konumu geçerli bir kimlik içermiyor.")

        try:
            latest_payload = self.client.get_location_latest(location_id)
        except OpenAQError as exc:
            self._log_import("failed", 0, str(exc))
            raise

        results = latest_payload.get("results") if isinstance(latest_payload, dict) else None
        if not isinstance(results, list):
            error = "OpenAQ ölçüm yanıtı beklenen listede değil."
            self._log_import("failed", 0, error)
            raise DataImportError(error)

        record_count = 0
        failed_count = 0

        try:
            local_location_id, station_id = self.import_location(location_data)

            with get_db_connection() as connection:
                cursor = connection.cursor(dictionary=True)
                try:
                    for item in results:
                        try:
                            parameter = item.get("parameter") or {}
                            if isinstance(parameter, dict):
                                code = parameter.get("code") or item.get("parameter")
                                name = parameter.get("name") or code
                                unit = item.get("unit") or parameter.get("unit") or ""
                            else:
                                code = parameter
                                name = parameter
                                unit = item.get("unit") or ""

                            value = item.get("value")
                            sensor_id = item.get("sensorId") or item.get("sensor_id")

                            dt = item.get("datetime") or {}
                            measured_at = dt.get("utc") if isinstance(dt, dict) else dt
                            if measured_at:
                                measured_at = str(measured_at).replace("Z", "+00:00")
                                parsed_at = datetime.fromisoformat(measured_at)
                                if parsed_at.tzinfo is not None:
                                    parsed_at = parsed_at.astimezone(timezone.utc).replace(tzinfo=None)
                                measured_at = parsed_at
                            else:
                                measured_at = datetime.fromisoformat(str(item.get("date") or ""))

                            if code is None or value is None or sensor_id is None:
                                failed_count += 1
                                continue

                            cursor.execute(
                                """
                                INSERT IGNORE INTO pollutants
                                    (pollutant_code, pollutant_name, default_unit)
                                VALUES (%s, %s, %s)
                                """,
                                (str(code)[:20], str(name)[:100], str(unit)[:20]),
                            )
                            cursor.execute(
                                "SELECT pollutant_id FROM pollutants WHERE pollutant_code = %s",
                                (str(code)[:20],),
                            )
                            pollutant_row = cursor.fetchone()
                            if not pollutant_row:
                                failed_count += 1
                                continue

                            cursor.execute(
                                """
                                INSERT IGNORE INTO sensors
                                    (station_id, pollutant_id, external_sensor_id)
                                VALUES (%s, %s, %s)
                                """,
                                (station_id, pollutant_row["pollutant_id"], f"openaq-{sensor_id}"),
                            )
                            cursor.execute(
                                "SELECT sensor_id FROM sensors WHERE station_id = %s AND pollutant_id = %s",
                                (station_id, pollutant_row["pollutant_id"]),
                            )
                            sensor_row = cursor.fetchone()
                            if not sensor_row:
                                failed_count += 1
                                continue

                            source_identifier = f"openaq://location/{location_id}/sensor/{sensor_id}/utc/{measured_at.isoformat()}"
                            cursor.execute(
                                """
                                INSERT IGNORE INTO measurements
                                    (sensor_id, measured_at, measurement_value, unit,
                                     source_identifier, source_type)
                                VALUES (%s, %s, %s, %s, %s, 'openaq')
                                """,
                                (
                                    sensor_row["sensor_id"],
                                    measured_at,
                                    value,
                                    str(unit)[:20],
                                    source_identifier,
                                ),
                            )
                            if cursor.rowcount == 1:
                                record_count += 1
                        except (ValueError, TypeError, OverflowError):
                            failed_count += 1

                    connection.commit()
                except Exception:
                    connection.rollback()
                    raise
                finally:
                    cursor.close()
        except OpenAQError:
            raise
        except Exception:
            error = "OpenAQ ölçümleri veritabanına aktarılırken hata oluştu."
            self._log_import("failed", record_count, error)
            raise DataImportError(error)

        status = "success" if failed_count == 0 else "partial"
        self._log_import(status, record_count, None if failed_count == 0 else f"{failed_count} kayıt aktarılmadı.")
        return {
            "status": status,
            "record_count": record_count,
            "skipped_count": failed_count,
        }


def import_status():
    client = OpenAQClient()
    return client.status()
