"""İstasyon, sensör, ölçüm, alarm ve aktarım JSON endpointleri."""

from flask import Blueprint, jsonify, request

from app.db import DatabaseConnectionError, get_db_connection
from app.services.crud import CrudService
from app.services.openaq_client import OpenAQClient, OpenAQError
from app.services.data_importer import DataImportError, DataImporter


api_bp = Blueprint("api", __name__, url_prefix="/api")
service = CrudService()


def success(data=None, status=200):
    return jsonify({"success": True, "data": data}), status


def failure(message, status=400):
    return jsonify({"success": False, "error": message}), status


def json_object():
    body = request.get_json(silent=True)
    return body if isinstance(body, dict) else {}


@api_bp.errorhandler(DatabaseConnectionError)
def handle_database_error(error):
    return failure(str(error), 503)


@api_bp.route("/stations", methods=["GET", "POST"])
def stations():
    if request.method == "GET":
        return success(service.list_stations())

    body = json_object()
    try:
        station_id = service.create_station(
            body.get("external_station_id"),
            body.get("station_name"),
            body.get("location_id"),
        )
        return success({"station_id": station_id}, 201)
    except ValueError as exc:
        return failure(str(exc))
    except DatabaseConnectionError as exc:
        return failure(str(exc), 503)
    except Exception:
        return failure("İstasyon oluşturulamadı.", 500)


@api_bp.route("/stations/<int:station_id>", methods=["GET", "PATCH"])
def station_detail(station_id):
    if request.method == "GET":
        station = service.get_station(station_id)
        return success(station) if station else failure("İstasyon bulunamadı.", 404)

    body = json_object()
    if not body or not any(key in body for key in ("station_name", "location_id")):
        return failure("Güncellenecek istasyon alanı gereklidir.")
    try:
        if not service.get_station(station_id):
            return failure("İstasyon bulunamadı.", 404)
        updated = service.update_station(
            station_id,
            station_name=body.get("station_name"),
            location_id=body.get("location_id"),
        )
        return success({"updated_rows": updated})
    except DatabaseConnectionError as exc:
        return failure(str(exc), 503)
    except Exception:
        return failure("İstasyon güncellenemedi.", 500)


@api_bp.route("/sensors", methods=["GET", "POST"])
def sensors():
    if request.method == "GET":
        return success(service.list_sensors(
            request.args.get("station_id", type=int),
            request.args.get("pollutant_id", type=int),
        ))

    body = json_object()
    try:
        sensor_id = service.create_sensor(
            body.get("station_id"),
            body.get("pollutant_id"),
            body.get("external_sensor_id"),
        )
        return success({"sensor_id": sensor_id}, 201)
    except ValueError as exc:
        return failure(str(exc))
    except DatabaseConnectionError as exc:
        return failure(str(exc), 503)
    except Exception:
        return failure("Sensör oluşturulamadı.", 500)


@api_bp.route("/sensors/<int:sensor_id>", methods=["GET", "PATCH"])
def sensor_detail(sensor_id):
    if request.method == "GET":
        sensor = service.get_sensor(sensor_id)
        return success(sensor) if sensor else failure("Sensör bulunamadı.", 404)

    body = json_object()
    if not body or "external_sensor_id" not in body:
        return failure("Güncellenecek sensör alanı gereklidir.")
    try:
        if not service.get_sensor(sensor_id):
            return failure("Sensör bulunamadı.", 404)
        updated = service.update_sensor(sensor_id, body.get("external_sensor_id"))
        return success({"updated_rows": updated})
    except DatabaseConnectionError as exc:
        return failure(str(exc), 503)
    except Exception:
        return failure("Sensör güncellenemedi.", 500)


@api_bp.route("/measurements", methods=["GET", "POST"])
def measurements():
    if request.method == "GET":
        return success(service.list_measurements(
            request.args.get("sensor_id", type=int),
            request.args.get("source_type"),
            request.args.get("start_at"),
            request.args.get("end_at"),
        ))

    body = json_object()
    try:
        measurement_id = service.create_measurement(
            body.get("sensor_id"),
            body.get("measured_at"),
            body.get("measurement_value"),
            body.get("unit"),
            body.get("source_identifier"),
            body.get("source_type", "openaq"),
        )
        return success({"measurement_id": measurement_id}, 201)
    except ValueError as exc:
        return failure(str(exc))
    except DatabaseConnectionError as exc:
        return failure(str(exc), 503)
    except Exception:
        return failure("Ölçüm oluşturulamadı.", 500)


@api_bp.route("/measurements/<int:measurement_id>", methods=["GET", "PATCH"])
def measurement_detail(measurement_id):
    if request.method == "GET":
        measurement = service.get_measurement(measurement_id)
        return success(measurement) if measurement else failure("Ölçüm bulunamadı.", 404)

    body = json_object()
    if not body or not any(key in body for key in ("measurement_value", "unit", "measured_at")):
        return failure("Güncellenecek ölçüm alanı gereklidir.")
    try:
        if not service.get_measurement(measurement_id):
            return failure("Ölçüm bulunamadı.", 404)
        updated = service.update_measurement(
            measurement_id,
            measurement_value=body.get("measurement_value"),
            unit=body.get("unit"),
            measured_at=body.get("measured_at"),
        )
        return success({"updated_rows": updated})
    except ValueError as exc:
        return failure(str(exc))
    except DatabaseConnectionError as exc:
        return failure(str(exc), 503)
    except Exception:
        return failure("Ölçüm güncellenemedi.", 500)


@api_bp.route("/alarms", methods=["GET"])
def alarms():
    try:
        return success(service.list_alarms(request.args.get("status")))
    except ValueError as exc:
        return failure(str(exc))


@api_bp.route("/alarms/<int:alarm_id>", methods=["GET"])
def alarm_detail(alarm_id):
    alarm = service.get_alarm(alarm_id)
    return success(alarm) if alarm else failure("Alarm bulunamadı.", 404)


@api_bp.route("/alarms/<int:alarm_id>/status", methods=["PATCH"])
def alarm_status(alarm_id):
    body = json_object()
    try:
        if not service.get_alarm(alarm_id):
            return failure("Alarm bulunamadı.", 404)
        updated = service.update_alarm_status(alarm_id, body.get("status"))
        return success({"updated_rows": updated})
    except ValueError as exc:
        return failure(str(exc))
    except DatabaseConnectionError as exc:
        return failure(str(exc), 503)
    except Exception:
        return failure("Alarm durumu güncellenemedi.", 500)


@api_bp.route("/import/openaq/<int:location_id>", methods=["POST"])
def import_openaq(location_id):
    client = OpenAQClient()
    if not client.is_configured():
        return success({"status": "disabled", "record_count": 0}, 200)

    importer = DataImporter(client)
    try:
        payload = client.get_location(location_id)
    except OpenAQError as exc:
        importer.record_failure(exc)
        return failure(str(exc), 502)

    try:
        results = payload.get("results")
        if not isinstance(results, list):
            importer.record_failure("OpenAQ konum yanıtı beklenen listede değil.")
            return failure("OpenAQ konum yanıtı beklenen biçimde değil.", 502)
        if not results:
            importer.record_failure("OpenAQ konumu bulunamadı.")
            return failure("OpenAQ konumu bulunamadı.", 404)
        if not isinstance(results[0], dict):
            importer.record_failure("OpenAQ konum kaydı beklenen nesne değil.")
            return failure("OpenAQ konum yanıtı beklenen biçimde değil.", 502)
        result = importer.import_location_latest(results[0])
        return success(result)
    except (OpenAQError, DataImportError) as exc:
        return failure(str(exc), 502)


@api_bp.route("/import/logs", methods=["GET"])
def import_logs():
    cursor = None
    try:
        with get_db_connection() as connection:
            cursor = connection.cursor(dictionary=True)
            cursor.execute(
                """
                SELECT import_log_id, source, started_at, ended_at,
                       status, record_count, error_details
                FROM data_import_logs
                ORDER BY started_at DESC, import_log_id DESC
                LIMIT 100
                """
            )
            rows = cursor.fetchall()
            return success(rows)
    except DatabaseConnectionError as exc:
        return failure(str(exc), 503)
    except Exception:
        return failure("Aktarım günlükleri alınamadı.", 500)
    finally:
        if cursor is not None:
            cursor.close()
