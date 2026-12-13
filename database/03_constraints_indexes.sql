-- SÂFÎ - 03: Ek indeksler
USE safi_air_quality;

-- Zaman serisi sorguları
SET @safi_index_exists = (
    SELECT COUNT(*) FROM information_schema.statistics
    WHERE table_schema = DATABASE()
      AND table_name = 'measurements'
      AND index_name = 'idx_measurements_sensor_time'
);
SET @safi_index_sql = IF(
    @safi_index_exists = 0,
    'CREATE INDEX idx_measurements_sensor_time ON measurements (sensor_id, measured_at)',
    'SELECT 1'
);
PREPARE safi_index_statement FROM @safi_index_sql;
EXECUTE safi_index_statement;
DEALLOCATE PREPARE safi_index_statement;

SET @safi_index_exists = (
    SELECT COUNT(*) FROM information_schema.statistics
    WHERE table_schema = DATABASE()
      AND table_name = 'measurements'
      AND index_name = 'idx_measurements_time'
);
SET @safi_index_sql = IF(
    @safi_index_exists = 0,
    'CREATE INDEX idx_measurements_time ON measurements (measured_at)',
    'SELECT 1'
);
PREPARE safi_index_statement FROM @safi_index_sql;
EXECUTE safi_index_statement;
DEALLOCATE PREPARE safi_index_statement;

SET @safi_index_exists = (
    SELECT COUNT(*) FROM information_schema.statistics
    WHERE table_schema = DATABASE()
      AND table_name = 'measurements'
      AND index_name = 'idx_measurements_source_type_time'
);
SET @safi_index_sql = IF(
    @safi_index_exists = 0,
    'CREATE INDEX idx_measurements_source_type_time ON measurements (source_type, measured_at)',
    'SELECT 1'
);
PREPARE safi_index_statement FROM @safi_index_sql;
EXECUTE safi_index_statement;
DEALLOCATE PREPARE safi_index_statement;

-- Aktif alarm ve istasyon sorguları
SET @safi_index_exists = (
    SELECT COUNT(*) FROM information_schema.statistics
    WHERE table_schema = DATABASE()
      AND table_name = 'alarms'
      AND index_name = 'idx_alarms_status'
);
SET @safi_index_sql = IF(
    @safi_index_exists = 0,
    'CREATE INDEX idx_alarms_status ON alarms (status, created_at)',
    'SELECT 1'
);
PREPARE safi_index_statement FROM @safi_index_sql;
EXECUTE safi_index_statement;
DEALLOCATE PREPARE safi_index_statement;

SET @safi_index_exists = (
    SELECT COUNT(*) FROM information_schema.statistics
    WHERE table_schema = DATABASE()
      AND table_name = 'alarms'
      AND index_name = 'idx_alarms_rule_status'
);
SET @safi_index_sql = IF(
    @safi_index_exists = 0,
    'CREATE INDEX idx_alarms_rule_status ON alarms (rule_id, status)',
    'SELECT 1'
);
PREPARE safi_index_statement FROM @safi_index_sql;
EXECUTE safi_index_statement;
DEALLOCATE PREPARE safi_index_statement;

SET @safi_index_exists = (
    SELECT COUNT(*) FROM information_schema.statistics
    WHERE table_schema = DATABASE()
      AND table_name = 'stations'
      AND index_name = 'idx_stations_location'
);
SET @safi_index_sql = IF(
    @safi_index_exists = 0,
    'CREATE INDEX idx_stations_location ON stations (location_id)',
    'SELECT 1'
);
PREPARE safi_index_statement FROM @safi_index_sql;
EXECUTE safi_index_statement;
DEALLOCATE PREPARE safi_index_statement;

-- Eşik kuralları
SET @safi_index_exists = (
    SELECT COUNT(*) FROM information_schema.statistics
    WHERE table_schema = DATABASE()
      AND table_name = 'threshold_rules'
      AND index_name = 'idx_threshold_active'
);
SET @safi_index_sql = IF(
    @safi_index_exists = 0,
    'CREATE INDEX idx_threshold_active ON threshold_rules (active, pollutant_id)',
    'SELECT 1'
);
PREPARE safi_index_statement FROM @safi_index_sql;
EXECUTE safi_index_statement;
DEALLOCATE PREPARE safi_index_statement;

SET @safi_index_exists = (
    SELECT COUNT(*) FROM information_schema.statistics
    WHERE table_schema = DATABASE()
      AND table_name = 'threshold_rules'
      AND index_name = 'idx_threshold_location'
);
SET @safi_index_sql = IF(
    @safi_index_exists = 0,
    'CREATE INDEX idx_threshold_location ON threshold_rules (location_id, active)',
    'SELECT 1'
);
PREPARE safi_index_statement FROM @safi_index_sql;
EXECUTE safi_index_statement;
DEALLOCATE PREPARE safi_index_statement;

-- OpenAQ dış sensör ve aktarım günlükleri
SET @safi_index_exists = (
    SELECT COUNT(*) FROM information_schema.statistics
    WHERE table_schema = DATABASE()
      AND table_name = 'sensors'
      AND index_name = 'idx_sensors_external'
);
SET @safi_index_sql = IF(
    @safi_index_exists = 0,
    'CREATE INDEX idx_sensors_external ON sensors (external_sensor_id)',
    'SELECT 1'
);
PREPARE safi_index_statement FROM @safi_index_sql;
EXECUTE safi_index_statement;
DEALLOCATE PREPARE safi_index_statement;

SET @safi_index_exists = (
    SELECT COUNT(*) FROM information_schema.statistics
    WHERE table_schema = DATABASE()
      AND table_name = 'data_import_logs'
      AND index_name = 'idx_import_status_time'
);
SET @safi_index_sql = IF(
    @safi_index_exists = 0,
    'CREATE INDEX idx_import_status_time ON data_import_logs (status, started_at)',
    'SELECT 1'
);
PREPARE safi_index_statement FROM @safi_index_sql;
EXECUTE safi_index_statement;
DEALLOCATE PREPARE safi_index_statement;

SET @safi_index_exists = (
    SELECT COUNT(*) FROM information_schema.statistics
    WHERE table_schema = DATABASE()
      AND table_name = 'alarm_audit_logs'
      AND index_name = 'idx_alarm_audit_alarm_time'
);
SET @safi_index_sql = IF(
    @safi_index_exists = 0,
    'CREATE INDEX idx_alarm_audit_alarm_time ON alarm_audit_logs (alarm_id, changed_at)',
    'SELECT 1'
);
PREPARE safi_index_statement FROM @safi_index_sql;
EXECUTE safi_index_statement;
DEALLOCATE PREPARE safi_index_statement;
