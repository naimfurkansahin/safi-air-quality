-- SÂFÎ - 04: Görünümler
USE safi_air_quality;

DROP VIEW IF EXISTS vw_station_measurement_summary;
DROP VIEW IF EXISTS vw_latest_measurements;
DROP VIEW IF EXISTS vw_active_alarms;
DROP VIEW IF EXISTS vw_daily_pollution_summary;

-- İstasyon ve kirletici bazlı ölçüm özeti
CREATE VIEW vw_station_measurement_summary AS
SELECT
    s.station_id,
    s.external_station_id,
    s.station_name,
    l.location_id,
    l.city,
    l.country,
    p.pollutant_id,
    p.pollutant_code,
    p.pollutant_name,
    p.default_unit,
    COUNT(m.measurement_id) AS measurement_count,
    AVG(m.measurement_value) AS average_value,
    MIN(m.measurement_value) AS minimum_value,
    MAX(m.measurement_value) AS maximum_value,
    MAX(m.measured_at) AS latest_measured_at
FROM stations s
JOIN locations l ON l.location_id = s.location_id
JOIN sensors sn ON sn.station_id = s.station_id
JOIN pollutants p ON p.pollutant_id = sn.pollutant_id
LEFT JOIN measurements m ON m.sensor_id = sn.sensor_id
GROUP BY
    s.station_id,
    s.external_station_id,
    s.station_name,
    l.location_id,
    l.city,
    l.country,
    p.pollutant_id,
    p.pollutant_code,
    p.pollutant_name,
    p.default_unit;

-- Her sensör için en son ölçüm
CREATE VIEW vw_latest_measurements AS
SELECT
    m.measurement_id,
    m.sensor_id,
    m.measured_at,
    m.measurement_value,
    m.unit,
    m.source_identifier,
    m.source_type,
    m.inserted_at,
    sn.external_sensor_id,
    sn.station_id,
    s.external_station_id,
    s.station_name,
    p.pollutant_id,
    p.pollutant_code,
    p.pollutant_name,
    l.location_id,
    l.city,
    l.country,
    l.latitude,
    l.longitude
FROM measurements m
JOIN sensors sn ON sn.sensor_id = m.sensor_id
JOIN stations s ON s.station_id = sn.station_id
JOIN locations l ON l.location_id = s.location_id
JOIN pollutants p ON p.pollutant_id = sn.pollutant_id
LEFT JOIN measurements newer
    ON newer.sensor_id = m.sensor_id
   AND newer.measured_at > m.measured_at
WHERE newer.measurement_id IS NULL;

-- Aktif alarm, ölçüm, sensör, istasyon ve kural ilişkileri
CREATE VIEW vw_active_alarms AS
SELECT
    a.alarm_id,
    a.created_at,
    a.status,
    m.measurement_id,
    m.sensor_id,
    m.measured_at,
    m.measurement_value,
    m.unit,
    m.source_type,
    r.rule_id,
    r.threshold_value,
    r.comparison_operator,
    r.description,
    p.pollutant_id,
    p.pollutant_code,
    p.pollutant_name,
    s.station_id,
    s.external_station_id,
    s.station_name,
    l.location_id,
    l.city,
    l.country
FROM alarms a
JOIN measurements m ON m.measurement_id = a.measurement_id
JOIN sensors sn ON sn.sensor_id = m.sensor_id
JOIN stations s ON s.station_id = sn.station_id
JOIN locations l ON l.location_id = s.location_id
JOIN threshold_rules r ON r.rule_id = a.rule_id
JOIN pollutants p ON p.pollutant_id = r.pollutant_id
WHERE a.status = 'active';

-- Günlük istasyon-kirletici özeti
CREATE VIEW vw_daily_pollution_summary AS
SELECT
    s.station_id,
    s.external_station_id,
    s.station_name,
    p.pollutant_id,
    p.pollutant_code,
    p.pollutant_name,
    m.unit,
    DATE(m.measured_at) AS measurement_date,
    COUNT(*) AS measurement_count,
    AVG(m.measurement_value) AS average_value,
    MIN(m.measurement_value) AS minimum_value,
    MAX(m.measurement_value) AS maximum_value
FROM measurements m
JOIN sensors sn ON sn.sensor_id = m.sensor_id
JOIN stations s ON s.station_id = sn.station_id
JOIN pollutants p ON p.pollutant_id = sn.pollutant_id
GROUP BY
    s.station_id,
    s.external_station_id,
    s.station_name,
    p.pollutant_id,
    p.pollutant_code,
    p.pollutant_name,
    m.unit,
    DATE(m.measured_at);
