-- SÂFÎ - 07: Tetikleyiciler
-- Yeni ölçümleri aktif eşik kurallarına göre alarm oluşturur.
-- Alarm durumu değişikliklerini denetim tablosuna kaydeder.
USE safi_air_quality;

DROP TRIGGER IF EXISTS trg_measurement_create_alarms;
DROP TRIGGER IF EXISTS trg_alarm_status_audit;

DELIMITER $$

CREATE TRIGGER trg_measurement_create_alarms
AFTER INSERT ON measurements
FOR EACH ROW
BEGIN
    INSERT IGNORE INTO alarms (measurement_id, rule_id, status)
    SELECT
        NEW.measurement_id,
        r.rule_id,
        'active'
    FROM threshold_rules r
    JOIN sensors s ON s.sensor_id = NEW.sensor_id
    JOIN stations st ON st.station_id = s.station_id
    WHERE r.active = TRUE
      AND r.pollutant_id = s.pollutant_id
      AND (r.location_id IS NULL OR r.location_id = st.location_id)
      AND (
            (r.comparison_operator = '>'  AND NEW.measurement_value > r.threshold_value)
         OR (r.comparison_operator = '>=' AND NEW.measurement_value >= r.threshold_value)
         OR (r.comparison_operator = '<'  AND NEW.measurement_value < r.threshold_value)
         OR (r.comparison_operator = '<=' AND NEW.measurement_value <= r.threshold_value)
         OR (r.comparison_operator = '='  AND NEW.measurement_value = r.threshold_value)
      );
END$$

CREATE TRIGGER trg_alarm_status_audit
AFTER UPDATE ON alarms
FOR EACH ROW
BEGIN
    IF NOT (NEW.status <=> OLD.status) THEN
        INSERT INTO alarm_audit_logs (
            alarm_id,
            old_status,
            new_status,
            changed_at
        ) VALUES (
            NEW.alarm_id,
            OLD.status,
            NEW.status,
            CURRENT_TIMESTAMP(3)
        );
    END IF;
END$$

DELIMITER ;
