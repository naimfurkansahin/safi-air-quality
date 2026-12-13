# SÂFÎ API

Tüm JSON yanıtları aşağıdaki temel biçimi kullanır:

```json
{"success": true, "data": {}}
```

Hata yanıtları:

```json
{"success": false, "error": "Anlaşılır hata mesajı"}
```

## İstasyonlar

### İstasyonları listele

`GET /api/stations`

Sorgu gövdesi yoktur.

```json
{"success": true, "data": [{"station_id": 1, "external_station_id": "S1", "station_name": "İstasyon", "location_id": 1}]}
```

### İstasyon oluştur

`POST /api/stations`

```json
{
  "external_station_id": "S1",
  "station_name": "İstasyon",
  "location_id": 1
}
```

Başarılı yanıt: `201`

```json
{"success": true, "data": {"station_id": 1}}
```

### İstasyon detayı

`GET /api/stations/{station_id}`

### İstasyon güncelle

`PATCH /api/stations/{station_id}`

```json
{
  "station_name": "Yeni istasyon adı",
  "location_id": 1
}
```

## Sensörler

### Sensörleri listele

`GET /api/sensors`

İsteğe bağlı filtreler:

- `station_id`
- `pollutant_id`

Örnek: `GET /api/sensors?station_id=1&pollutant_id=2`

### Sensör oluştur

`POST /api/sensors`

```json
{
  "station_id": 1,
  "pollutant_id": 2,
  "external_sensor_id": "OPENAQ-SENSOR-1"
}
```

Başarılı yanıt: `201`

```json
{"success": true, "data": {"sensor_id": 1}}
```

### Sensör detayı

`GET /api/sensors/{sensor_id}`

### Sensör güncelle

`PATCH /api/sensors/{sensor_id}`

```json
{"external_sensor_id": "YENI-SENSOR-KIMLIK"}
```

## Ölçümler

### Ölçümleri listele

`GET /api/measurements`

İsteğe bağlı filtreler:

- `sensor_id`
- `source_type`: `openaq` veya `synthetic`
- `start_at`: `YYYY-MM-DD HH:MM:SS`
- `end_at`: `YYYY-MM-DD HH:MM:SS`

Örnek: `GET /api/measurements?sensor_id=1&source_type=openaq`

### Ölçüm oluştur

`POST /api/measurements`

```json
{
  "sensor_id": 1,
  "measured_at": "2026-12-13 10:00:00",
  "measurement_value": 42.5,
  "unit": "ug/m3",
  "source_identifier": "OPENAQ://SENSOR/1/TIME/2026-12-13T10:00:00Z",
  "source_type": "openaq"
}
```

Başarılı yanıt: `201`

```json
{"success": true, "data": {"measurement_id": 1}}
```

### Ölçüm detayı

`GET /api/measurements/{measurement_id}`

### Ölçüm güncelle

`PATCH /api/measurements/{measurement_id}`

```json
{
  "measurement_value": 40.25,
  "unit": "ug/m3",
  "measured_at": "2026-12-13 10:30:00"
}
```

## Alarmlar

### Alarmları listele

`GET /api/alarms`

İsteğe bağlı filtre:

- `status`: `active`, `acknowledged`, `resolved`

Örnek: `GET /api/alarms?status=active`

### Alarm detayı

`GET /api/alarms/{alarm_id}`

### Alarm durumunu güncelle

`PATCH /api/alarms/{alarm_id}/status`

```json
{"status": "acknowledged"}
```

Geçerli değerler: `active`, `acknowledged`, `resolved`.

Durum değişikliği mevcut `trg_alarm_status_audit` tetikleyicisi tarafından `alarm_audit_logs` tablosuna kaydedilir.

## OpenAQ aktarımı

### Konum ölçümlerini aktar

`POST /api/import/openaq/{location_id}`

Anahtar yapılandırılmamışsa yanıt:

```json
{
  "success": true,
  "data": {
    "status": "disabled",
    "record_count": 0
  }
}
```

Aktarım başarılıysa:

```json
{
  "success": true,
  "data": {
    "status": "success",
    "record_count": 25,
    "skipped_count": 0
  }
}
```

API hatalarında HTTP durum kodu `502` ve güvenli hata mesajı döndürülür.

### Aktarım günlüklerini listele

`GET /api/import/logs`

Bu endpoint veritabanından en son 100 aktarım kaydı döndürür.

## Genel hata kodları

- `400`: Geçersiz JSON veya alan değeri
- `404`: İstenen kayıt bulunamadı
- `500`: Sunucu veya veritabanı hatası
- `502`: OpenAQ hizmeti veya aktarım hatası
