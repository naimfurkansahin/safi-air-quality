-- SÂFÎ - 08: Sentetik örnek veriler
-- Tüm veriler açıkça gösterim amaçlıdır ve gerçek OpenAQ ölçümü değildir.
USE safi_air_quality;

INSERT IGNORE INTO locations (
    city, country, latitude, longitude
) VALUES
    ('Sentetik-İstanbul', 'Türkiye', 41.008200, 28.978400),
    ('Sentetik-Ankara', 'Türkiye', 39.920800, 32.854100);

INSERT IGNORE INTO pollutants (
    pollutant_code, pollutant_name, default_unit
) VALUES
    ('PM25-SYNTH', 'Sentetik PM2.5 Gösterim Kirleticisi', 'ug/m3'),
    ('PM10-SYNTH', 'Sentetik PM10 Gösterim Kirleticisi', 'ug/m3');

INSERT IGNORE INTO stations (
    external_station_id, station_name, location_id
)
SELECT
    'SYNTH-IST-001',
    'Sentetik İstanbul Gösterim İstasyonu',
    l.location_id
FROM locations l
WHERE l.city = 'Sentetik-İstanbul'
  AND l.country = 'Türkiye';

INSERT IGNORE INTO stations (
    external_station_id, station_name, location_id
)
SELECT
    'SYNTH-ANK-001',
    'Sentetik Ankara Gösterim İstasyonu',
    l.location_id
FROM locations l
WHERE l.city = 'Sentetik-Ankara'
  AND l.country = 'Türkiye';

INSERT IGNORE INTO sensors (
    station_id, pollutant_id, external_sensor_id
)
SELECT
    s.station_id,
    p.pollutant_id,
    'SYNTH-SENSOR-IST-PM25'
FROM stations s
JOIN pollutants p ON p.pollutant_code = 'PM25-SYNTH'
WHERE s.external_station_id = 'SYNTH-IST-001';

INSERT IGNORE INTO sensors (
    station_id, pollutant_id, external_sensor_id
)
SELECT
    s.station_id,
    p.pollutant_id,
    'SYNTH-SENSOR-IST-PM10'
FROM stations s
JOIN pollutants p ON p.pollutant_code = 'PM10-SYNTH'
WHERE s.external_station_id = 'SYNTH-IST-001';

INSERT IGNORE INTO sensors (
    station_id, pollutant_id, external_sensor_id
)
SELECT
    s.station_id,
    p.pollutant_id,
    'SYNTH-SENSOR-ANK-PM25'
FROM stations s
JOIN pollutants p ON p.pollutant_code = 'PM25-SYNTH'
WHERE s.external_station_id = 'SYNTH-ANK-001';

INSERT INTO threshold_rules (
    pollutant_id,
    location_id,
    threshold_value,
    comparison_operator,
    active,
    description
)
SELECT
    p.pollutant_id,
    l.location_id,
    35.0000,
    '>=',
    TRUE,
    'Sentetik gösterim eşiği; resmî sağlık sınırı değildir.'
FROM pollutants p
JOIN locations l
  ON l.city = 'Sentetik-İstanbul'
 AND l.country = 'Türkiye'
WHERE p.pollutant_code = 'PM25-SYNTH'
  AND NOT EXISTS (
      SELECT 1
      FROM threshold_rules r
      WHERE r.pollutant_id = p.pollutant_id
        AND r.location_id = l.location_id
        AND r.threshold_value = 35.0000
        AND r.comparison_operator = '>='
        AND r.description = 'Sentetik gösterim eşiği; resmî sağlık sınırı değildir.'
  );

INSERT IGNORE INTO measurements (
    sensor_id,
    measured_at,
    measurement_value,
    unit,
    source_identifier,
    source_type
)
SELECT
    sn.sensor_id,
    '2026-01-01 10:00:00.000',
    42.5000,
    'ug/m3',
    'SYNTHETIC://SEED/IST-PM25/2026-01-01T10:00:00Z',
    'synthetic'
FROM sensors sn
JOIN stations s ON s.station_id = sn.station_id
JOIN pollutants p ON p.pollutant_id = sn.pollutant_id
WHERE s.external_station_id = 'SYNTH-IST-001'
  AND p.pollutant_code = 'PM25-SYNTH';

INSERT IGNORE INTO measurements (
    sensor_id,
    measured_at,
    measurement_value,
    unit,
    source_identifier,
    source_type
)
SELECT
    sn.sensor_id,
    '2026-01-01 11:00:00.000',
    28.7500,
    'ug/m3',
    'SYNTHETIC://SEED/IST-PM25/2026-01-01T11:00:00Z',
    'synthetic'
FROM sensors sn
JOIN stations s ON s.station_id = sn.station_id
JOIN pollutants p ON p.pollutant_id = sn.pollutant_id
WHERE s.external_station_id = 'SYNTH-IST-001'
  AND p.pollutant_code = 'PM25-SYNTH';

INSERT IGNORE INTO measurements (
    sensor_id,
    measured_at,
    measurement_value,
    unit,
    source_identifier,
    source_type
)
SELECT
    sn.sensor_id,
    '2026-01-01 12:00:00.000',
    18.2500,
    'ug/m3',
    'SYNTHETIC://SEED/ANK-PM25/2026-01-01T12:00:00Z',
    'synthetic'
FROM sensors sn
JOIN stations s ON s.station_id = sn.station_id
JOIN pollutants p ON p.pollutant_id = sn.pollutant_id
WHERE s.external_station_id = 'SYNTH-ANK-001'
  AND p.pollutant_code = 'PM25-SYNTH';

INSERT INTO data_import_logs (
    source,
    started_at,
    ended_at,
    status,
    record_count,
    error_details
)
SELECT
    'synthetic_seed',
    '2026-01-01 12:30:00.000',
    '2026-01-01 12:30:01.000',
    'success',
    3,
    NULL
WHERE NOT EXISTS (
    SELECT 1
    FROM data_import_logs
    WHERE source = 'synthetic_seed'
      AND started_at = '2026-01-01 12:30:00.000'
);
