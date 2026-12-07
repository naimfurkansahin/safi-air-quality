-- SÂFÎ - 03: Ek indeksler
USE safi_air_quality;
CREATE INDEX idx_measurements_sensor_time ON measurements(sensor_id, measured_at);
CREATE INDEX idx_alarms_status ON alarms(status, created_at);
CREATE INDEX idx_threshold_active ON threshold_rules(active, pollutant_id);
CREATE INDEX idx_stations_location ON stations(location_id);
