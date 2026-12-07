-- SÂFÎ - 09: Manuel SQL test sorguları
-- Sonraki aşamada tablo dolduktan sonra kullanılacaktır.
USE safi_air_quality;
SELECT COUNT(*) AS location_count FROM locations;
SELECT COUNT(*) AS measurement_count FROM measurements;
SELECT COUNT(*) AS alarm_count FROM alarms;
