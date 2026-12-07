# Veritabanı Tasarımı

## Varlıklar ve ilişkiler

- `locations` şehir, ülke ve koordinatları tutar.
- `stations`, bir location'a bağlıdır ve OpenAQ dış istasyon kimliğiyle tekildir.
- `pollutants`, kirletici kodu, adı ve varsayılan birimini tutar.
- `sensors`, bir istasyonun hangi kirleticiyi ölçebildiğini station-pollutant ilişkisiyle ifade eder.
- `measurements`, bir sensörün zaman damgalı değerini tutar. Kaynak kimliği benzersizdir; aynı OpenAQ kaydı tekrar aktarılmaz.
- `threshold_rules`, kirletici ve isteğe bağlı location bazlı iş kuralıdır.
- `alarms`, bir measurement ile tetikleyen rule arasındaki ilişkiyi tutar.
- `data_import_logs`, veri aktarımı sonucunu ve hata ayrıntısını tutar.
- `alarm_audit_logs`, alarm durum değişikliklerinin geçmişini tutar.

## 3NF değerlendirmesi
Her tablo birincil anahtara sahiptir. Tekrarlayan şehir ve ülke bilgileri locations tablosunda tutulur; istasyon konumu stations yerine location_id üzerinden ilişkilendirilir. Kirletici bilgileri ayrı tutulur ve ölçümlerde tekrar edilmez. `sensors` tablosu aynı istasyon-pollutant çiftini birer kez temsil eder. Alarmın tetikleyen ölçüm ve kuralı ayrı yabancı anahtarlarla tutulur; türetilmiş durum yalnızca alarm ve denetim kayıtlarında saklanır.

## Beklenen kısıtlar
- Benzersiz: dış istasyon kimliği, istasyon-pollutant çifti, kaynak ölçüm kimliği ve ölçüm-kural çifti.
- Yabancı anahtarlar silme/şema tutarlılığı sağlar.
- `source_type` yalnızca `openaq` veya `synthetic` olabilir.
- Alarm durumları ve aktarım durumları CHECK kısıtlarıyla sınırlanmıştır.

## Planlanan nesneler
Görünümler: `vw_latest_measurements`, `vw_active_alarms`, `vw_daily_pollution_summary`. Fonksiyonlar: `fn_hourly_average`, `fn_daily_average`. Prosedürler: `sp_get_measurement_history`, `sp_get_active_alarms`, `sp_get_station_summary`. Tetikleyiciler ölçüm ekleme ve alarm durum değişimi için tasarlanacaktır.
