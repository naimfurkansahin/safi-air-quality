-- SÂFÎ - 06: Saklı prosedürler
USE safi_air_quality;

DROP PROCEDURE IF EXISTS sp_get_measurement_history;
DROP PROCEDURE IF EXISTS sp_get_active_alarms;
DROP PROCEDURE IF EXISTS sp_get_station_summary;

DELIMITER $$

CREATE PROCEDURE sp_get_measurement_history(
    IN p_sensor_id INT UNSIGNED,
    IN p_start_at DATETIME(3),
    IN p_end_at DATETIME(3)
)
SQL SECURITY INVOKER
BEGIN
    IF p_sensor_id IS NULL
       OR p_start_at IS NULL
       OR p_end_at IS NULL
       OR p_end_at < p_start_at THEN
        SELECT
            m.measurement_id,
            m.sensor_id,
            m.measured_at,
            m.measurement_value,
            m.unit,
            m.source_identifier,
            m.source_type,
            m.inserted_at
        FROM measurements m
        WHERE 1 = 0;
    ELSE
        SELECT
            m.measurement_id,
            m.sensor_id,
            m.measured_at,
            m.measurement_value,
            m.unit,
            m.source_identifier,
            m.source_type,
            m.inserted_at
        FROM measurements m
        WHERE m.sensor_id = p_sensor_id
          AND m.measured_at >= p_start_at
          AND m.measured_at <= p_end_at
        ORDER BY m.measured_at DESC, m.measurement_id DESC;
    END IF;
END$$

CREATE PROCEDURE sp_get_active_alarms()
SQL SECURITY INVOKER
BEGIN
    SELECT
        a.alarm_id,
        a.measurement_id,
        a.rule_id,
        a.created_at,
        a.status,
        m.measured_at,
        m.measurement_value,
        m.unit,
        r.threshold_value,
        r.comparison_operator,
        r.description,
        p.pollutant_id,
        p.pollutant_code,
        p.pollutant_name,
        s.station_id,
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
    WHERE a.status = 'active'
    ORDER BY a.created_at DESC, a.alarm_id DESC;
END$$

CREATE PROCEDURE sp_get_station_summary()
SQL SECURITY INVOKER
BEGIN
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
        p.default_unit
    ORDER BY s.station_name, p.pollutant_code;
END$$

DELIMITER ;
