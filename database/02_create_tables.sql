-- SÂFÎ - 02: Temel tablolar
USE safi_air_quality;

CREATE TABLE IF NOT EXISTS locations (
    location_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    city VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL,
    latitude DECIMAL(9,6),
    longitude DECIMAL(9,6),
    UNIQUE KEY uq_location_coordinates (city, country, latitude, longitude),
    CONSTRAINT chk_location_city CHECK (CHAR_LENGTH(city) > 0),
    CONSTRAINT chk_location_country CHECK (CHAR_LENGTH(country) > 0),
    CONSTRAINT chk_location_latitude CHECK (latitude IS NULL OR (latitude >= -90 AND latitude <= 90)),
    CONSTRAINT chk_location_longitude CHECK (longitude IS NULL OR (longitude >= -180 AND longitude <= 180))
);

CREATE TABLE IF NOT EXISTS pollutants (
    pollutant_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    pollutant_code VARCHAR(20) NOT NULL,
    pollutant_name VARCHAR(100) NOT NULL,
    default_unit VARCHAR(20) NOT NULL,
    UNIQUE KEY uq_pollutant_code (pollutant_code),
    CONSTRAINT chk_pollutant_code CHECK (CHAR_LENGTH(pollutant_code) > 0),
    CONSTRAINT chk_pollutant_name CHECK (CHAR_LENGTH(pollutant_name) > 0),
    CONSTRAINT chk_pollutant_unit CHECK (CHAR_LENGTH(default_unit) > 0)
);

CREATE TABLE IF NOT EXISTS stations (
    station_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    external_station_id VARCHAR(100) NOT NULL,
    station_name VARCHAR(200) NOT NULL,
    location_id INT UNSIGNED NOT NULL,
    UNIQUE KEY uq_external_station (external_station_id),
    CONSTRAINT chk_external_station_id CHECK (CHAR_LENGTH(external_station_id) > 0),
    CONSTRAINT chk_station_name CHECK (CHAR_LENGTH(station_name) > 0),
    CONSTRAINT fk_stations_location FOREIGN KEY (location_id)
        REFERENCES locations(location_id)
);

CREATE TABLE IF NOT EXISTS sensors (
    sensor_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    station_id INT UNSIGNED NOT NULL,
    pollutant_id INT UNSIGNED NOT NULL,
    external_sensor_id VARCHAR(100),
    UNIQUE KEY uq_station_pollutant (station_id, pollutant_id),
    UNIQUE KEY uq_external_sensor (external_sensor_id),
    CONSTRAINT chk_external_sensor_id CHECK (external_sensor_id IS NULL OR CHAR_LENGTH(external_sensor_id) > 0),
    CONSTRAINT fk_sensors_station FOREIGN KEY (station_id)
        REFERENCES stations(station_id),
    CONSTRAINT fk_sensors_pollutant FOREIGN KEY (pollutant_id)
        REFERENCES pollutants(pollutant_id)
);

CREATE TABLE IF NOT EXISTS measurements (
    measurement_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    sensor_id INT UNSIGNED NOT NULL,
    measured_at DATETIME(3) NOT NULL,
    measurement_value DECIMAL(12,4) NOT NULL,
    unit VARCHAR(20) NOT NULL,
    source_identifier VARCHAR(255) NOT NULL,
    source_type VARCHAR(20) NOT NULL,
    inserted_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    UNIQUE KEY uq_measurement_source (source_identifier),
    UNIQUE KEY uq_sensor_measurement_time (sensor_id, measured_at),
    CONSTRAINT chk_measurement_value CHECK (measurement_value >= 0),
    CONSTRAINT chk_measurement_unit CHECK (CHAR_LENGTH(unit) > 0),
    CONSTRAINT chk_measurement_source_identifier CHECK (CHAR_LENGTH(source_identifier) > 0),
    CONSTRAINT fk_measurements_sensor FOREIGN KEY (sensor_id)
        REFERENCES sensors(sensor_id),
    CONSTRAINT chk_measurement_source_type CHECK (source_type IN ('openaq','synthetic'))
);

CREATE TABLE IF NOT EXISTS threshold_rules (
    rule_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    pollutant_id INT UNSIGNED NOT NULL,
    location_id INT UNSIGNED NULL,
    threshold_value DECIMAL(12,4) NOT NULL,
    comparison_operator VARCHAR(2) NOT NULL,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    description VARCHAR(255),
    CONSTRAINT chk_threshold_value CHECK (threshold_value >= 0),
    CONSTRAINT fk_rules_pollutant FOREIGN KEY (pollutant_id)
        REFERENCES pollutants(pollutant_id),
    CONSTRAINT fk_rules_location FOREIGN KEY (location_id)
        REFERENCES locations(location_id),
    CONSTRAINT chk_rule_operator CHECK (comparison_operator IN ('>','>=','<','<=','='))
);

CREATE TABLE IF NOT EXISTS alarms (
    alarm_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    measurement_id BIGINT UNSIGNED NOT NULL,
    rule_id INT UNSIGNED NOT NULL,
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    UNIQUE KEY uq_measurement_rule (measurement_id, rule_id),
    CONSTRAINT fk_alarms_measurement FOREIGN KEY (measurement_id)
        REFERENCES measurements(measurement_id),
    CONSTRAINT fk_alarms_rule FOREIGN KEY (rule_id)
        REFERENCES threshold_rules(rule_id),
    CONSTRAINT chk_alarm_status CHECK (status IN ('active','acknowledged','resolved'))
);

CREATE TABLE IF NOT EXISTS data_import_logs (
    import_log_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    source VARCHAR(50) NOT NULL,
    started_at DATETIME(3) NOT NULL,
    ended_at DATETIME(3),
    status VARCHAR(20) NOT NULL,
    record_count INT UNSIGNED NOT NULL DEFAULT 0,
    error_details TEXT,
    CONSTRAINT chk_import_source CHECK (CHAR_LENGTH(source) > 0),
    CONSTRAINT chk_import_time CHECK (ended_at IS NULL OR ended_at >= started_at),
    CONSTRAINT chk_import_status CHECK (status IN ('running','success','partial','failed'))
);

CREATE TABLE IF NOT EXISTS alarm_audit_logs (
    audit_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    alarm_id BIGINT UNSIGNED NOT NULL,
    old_status VARCHAR(20),
    new_status VARCHAR(20) NOT NULL,
    changed_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    CONSTRAINT fk_audit_alarm FOREIGN KEY (alarm_id)
        REFERENCES alarms(alarm_id),
    CONSTRAINT chk_audit_old_status CHECK (old_status IS NULL OR old_status IN ('active','acknowledged','resolved')),
    CONSTRAINT chk_audit_new_status CHECK (new_status IN ('active','acknowledged','resolved'))
);
