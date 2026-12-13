-- SÂFÎ - 09: Manuel SQL test sorguları
USE safi_air_quality;

-- Temel tablo sayıları
SELECT 'locations' AS table_name, COUNT(*) AS row_count FROM locations
UNION ALL SELECT 'pollutants', COUNT(*) FROM pollutants
UNION ALL SELECT 'stations', COUNT(*) FROM stations
UNION ALL SELECT 'sensors', COUNT(*) FROM sensors
UNION ALL SELECT 'measurements', COUNT(*) FROM measurements
UNION ALL SELECT 'threshold_rules', COUNT(*) FROM threshold_rules
UNION ALL SELECT 'alarms', COUNT(*) FROM alarms
UNION ALL SELECT 'data_import_logs', COUNT(*) FROM data_import_logs
UNION ALL SELECT 'alarm_audit_logs', COUNT(*) FROM alarm_audit_logs;

-- Yabancı anahtar doğrulaması
SELECT
    table_name,
    constraint_name,
    referenced_table_name
FROM information_schema.referential_constraints
WHERE constraint_schema = DATABASE()
ORDER BY table_name, constraint_name;

-- Görünüm, fonksiyon, prosedür ve tetik varlıkları
SELECT table_name AS object_name, 'VIEW' AS object_type
FROM information_schema.views
WHERE table_schema = DATABASE()
  AND table_name IN (
      'vw_station_measurement_summary',
      'vw_latest_measurements',
      'vw_active_alarms',
      'vw_daily_pollution_summary'
  )
UNION ALL
SELECT routine_name, 'ROUTINE'
FROM information_schema.routines
WHERE routine_schema = DATABASE()
  AND routine_name IN (
      'fn_hourly_average',
      'fn_daily_average',
      'sp_get_measurement_history',
      'sp_get_active_alarms',
      'sp_get_station_summary'
  )
UNION ALL
SELECT trigger_name, 'TRIGGER'
FROM information_schema.triggers
WHERE trigger_schema = DATABASE()
  AND trigger_name IN (
      'trg_measurement_create_alarms',
      'trg_alarm_status_audit'
  );

-- Tekrar çalıştırılabilen örnek sorgular
SELECT * FROM vw_station_measurement_summary;
SELECT * FROM vw_latest_measurements;
SELECT * FROM vw_active_alarms;
SELECT * FROM vw_daily_pollution_summary;

CALL sp_get_station_summary();
CALL sp_get_active_alarms();

-- Tüm aşağıdaki değişiklikler rollback ile temizlenir.
START TRANSACTION;

INSERT IGNORE INTO locations (
    city,
    country,
    latitude,
    longitude
) VALUES (
    'TEST-SAFI-SQL',
    'TEST',
    39.000000,
    32.000000
);

INSERT IGNORE INTO pollutants (
    pollutant_code,
    pollutant_name,
    default_unit
) VALUES (
    'TEST-SAFI',
    'SÂFÎ SQL Test Kirleticisi',
    'test-unit'
);

INSERT IGNORE INTO stations (
    external_station_id,
    station_name,
    location_id
)
SELECT
    'TEST-SAFI-STATION',
    'SÂFÎ SQL Test İstasyonu',
    l.location_id
FROM locations l
WHERE l.city = 'TEST-SAFI-SQL'
  AND l.country = 'TEST';

INSERT IGNORE INTO sensors (
    station_id,
    pollutant_id,
    external_sensor_id
)
SELECT
    s.station_id,
    p.pollutant_id,
    'TEST-SAFI-SENSOR'
FROM stations s
JOIN pollutants p ON p.pollutant_code = 'TEST-SAFI'
WHERE s.external_station_id = 'TEST-SAFI-STATION';

INSERT IGNORE INTO threshold_rules (
    pollutant_id,
    location_id,
    threshold_value,
    comparison_operator,
    active,
    description
)
SELECT
    p.pollutant_id,
    s.location_id,
    100.0000,
    '>=',
    TRUE,
    'SQL test eşiği'
FROM pollutants p
JOIN stations s ON s.external_station_id = 'TEST-SAFI-STATION'
WHERE p.pollutant_code = 'TEST-SAFI';

SET @test_location_id = (
    SELECT location_id
    FROM locations
    WHERE city = 'TEST-SAFI-SQL'
      AND country = 'TEST'
    LIMIT 1
);

SET @test_sensor_id = (
    SELECT sn.sensor_id
    FROM sensors sn
    JOIN stations s ON s.station_id = sn.station_id
    WHERE s.external_station_id = 'TEST-SAFI-STATION'
      AND sn.external_sensor_id = 'TEST-SAFI-SENSOR'
    LIMIT 1
);

SET @test_rule_id = (
    SELECT r.rule_id
    FROM threshold_rules r
    JOIN pollutants p ON p.pollutant_id = r.pollutant_id
    WHERE p.pollutant_code = 'TEST-SAFI'
      AND r.location_id = @test_location_id
      AND r.description = 'SQL test eşiği'
    LIMIT 1
);

INSERT IGNORE INTO measurements (
    sensor_id,
    measured_at,
    measurement_value,
    unit,
    source_identifier,
    source_type
) VALUES (
    @test_sensor_id,
    '2026-12-13 10:00:00.000',
    125.5000,
    'test-unit',
    'TEST-SAFI://MEASUREMENTS/2026-12-13T10:00:00Z',
    'synthetic'
);

SET @test_measurement_id = (
    SELECT measurement_id
    FROM measurements
    WHERE source_identifier = 'TEST-SAFI://MEASUREMENTS/2026-12-13T10:00:00Z'
    LIMIT 1
);

SELECT
    @test_measurement_id AS test_measurement_id,
    COUNT(*) AS generated_alarm_count
FROM alarms
WHERE measurement_id = @test_measurement_id
  AND rule_id = @test_rule_id;

-- Aynı ölçüm kaydını tekrar eklemeyi dene
INSERT IGNORE INTO measurements (
    sensor_id,
    measured_at,
    measurement_value,
    unit,
    source_identifier,
    source_type
) VALUES (
    @test_sensor_id,
    '2026-12-13 10:00:00.000',
    125.5000,
    'test-unit',
    'TEST-SAFI://MEASUREMENTS/2026-12-13T10:00:00Z',
    'synthetic'
);

SELECT
    @test_measurement_id AS test_measurement_id,
    COUNT(*) AS measurement_count_after_duplicate_attempt
FROM measurements
WHERE source_identifier = 'TEST-SAFI://MEASUREMENTS/2026-12-13T10:00:00Z';

-- Aynı alarmın doğrudan tekrar oluşturulmasını engelle
INSERT IGNORE INTO alarms (
    measurement_id,
    rule_id,
    status
) VALUES (
    @test_measurement_id,
    @test_rule_id,
    'active'
);

SELECT
    COUNT(*) AS alarm_count_after_duplicate_attempt
FROM alarms
WHERE measurement_id = @test_measurement_id
  AND rule_id = @test_rule_id;

SET @test_alarm_id = (
    SELECT alarm_id
    FROM alarms
    WHERE measurement_id = @test_measurement_id
      AND rule_id = @test_rule_id
    LIMIT 1
);

UPDATE alarms
SET status = 'acknowledged'
WHERE alarm_id = @test_alarm_id;

SELECT
    COUNT(*) AS audit_count_after_status_change
FROM alarm_audit_logs
WHERE alarm_id = @test_alarm_id
  AND old_status = 'active'
  AND new_status = 'acknowledged';

SELECT
    fn_hourly_average(@test_sensor_id, '2026-12-13 09:00:00.000', '2026-12-13 11:00:00.000') AS hourly_average,
    fn_daily_average(@test_sensor_id, '2026-12-13 00:00:00.000', '2026-12-13 23:59:59.999') AS daily_average;

CALL sp_get_measurement_history(
    @test_sensor_id,
    '2026-12-13 00:00:00.000',
    '2026-12-13 23:59:59.999'
);

ROLLBACK;
