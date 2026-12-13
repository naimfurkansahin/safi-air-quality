-- SÂFÎ - 05: SQL fonksiyonları
USE safi_air_quality;

DROP FUNCTION IF EXISTS fn_hourly_average;
DROP FUNCTION IF EXISTS fn_daily_average;

DELIMITER $$

CREATE FUNCTION fn_hourly_average(
    p_sensor_id INT UNSIGNED,
    p_start_at DATETIME(3),
    p_end_at DATETIME(3)
)
RETURNS DECIMAL(12,4)
NOT DETERMINISTIC
READS SQL DATA
SQL SECURITY INVOKER
BEGIN
    IF p_sensor_id IS NULL
       OR p_start_at IS NULL
       OR p_end_at IS NULL
       OR p_end_at < p_start_at THEN
        RETURN NULL;
    END IF;

    RETURN (
        SELECT ROUND(AVG(m.measurement_value), 4)
        FROM measurements m
        JOIN sensors s ON s.sensor_id = m.sensor_id
        JOIN pollutants p ON p.pollutant_id = s.pollutant_id
        WHERE m.sensor_id = p_sensor_id
          AND m.measured_at >= p_start_at
          AND m.measured_at <= p_end_at
    );
END$$

CREATE FUNCTION fn_daily_average(
    p_sensor_id INT UNSIGNED,
    p_start_at DATETIME(3),
    p_end_at DATETIME(3)
)
RETURNS DECIMAL(12,4)
NOT DETERMINISTIC
READS SQL DATA
SQL SECURITY INVOKER
BEGIN
    IF p_sensor_id IS NULL
       OR p_start_at IS NULL
       OR p_end_at IS NULL
       OR p_end_at < p_start_at THEN
        RETURN NULL;
    END IF;

    RETURN (
        SELECT ROUND(AVG(m.measurement_value), 4)
        FROM measurements m
        JOIN sensors s ON s.sensor_id = m.sensor_id
        JOIN pollutants p ON p.pollutant_id = s.pollutant_id
        WHERE m.sensor_id = p_sensor_id
          AND m.measured_at >= p_start_at
          AND m.measured_at <= p_end_at
    );
END$$

DELIMITER ;
