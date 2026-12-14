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

Yanıt, istasyon ve bağlı konum bilgilerini içerir (`station_id`, `external_station_id`, `station_name`, `location_id`, `city`, `country`, `latitude`, `longitude`).

### İstasyon oluştur

`POST /api/stations`

```json
{"external_station_id": "S1", "station_name": "İstasyon", "location_id": 1}
```

Başarılı yanıt `201` döner.

### İstasyon detayı/güncelleme

- `GET /api/stations/{station_id}`
- `PATCH /api/stations/{station_id}`

Güncelleme gövdesinde `station_name` ve/veya `location_id` kullanılabilir.

## Sensörler

### Sensörleri listele

`GET /api/sensors`

İsteğe bağlı filtreler: `station_id`, `pollutant_id`. Yanıt sensör, istasyon ve kirletici alanlarını içerir.

### Sensör oluştur/detay/güncelle

- `POST /api/sensors` — `station_id`, `pollutant_id`, isteğe bağlı `external_sensor_id`; başarı `201`.
- `GET /api/sensors/{sensor_id}`
- `PATCH /api/sensors/{sensor_id}` — `external_sensor_id`.

## Ölçümler

### Ölçümleri listele

`GET /api/measurements`

İsteğe bağlı filtreler: `sensor_id`, `source_type` (`openaq` veya `synthetic`), `start_at`, `end_at` (tarih/saat).

### Ölçüm oluştur/detay/güncelle

- `POST /api/measurements` — `sensor_id`, `measured_at`, `measurement_value`, `unit`, `source_identifier`, isteğe bağlı `source_type`; başarı `201`.
- `GET /api/measurements/{measurement_id}`
- `PATCH /api/measurements/{measurement_id}` — `measurement_value`, `unit` ve/veya `measured_at`.

Negatif, NaN veya sonsuz ölçüm değeri kabul edilmez. Ölçüm kayıtlarının tekrarını şemadaki benzersiz kısıtlar önler.

## Alarmlar

- `GET /api/alarms` — isteğe bağlı `status` filtresi: `active`, `acknowledged`, `resolved`.
- `GET /api/alarms/{alarm_id}`
- `PATCH /api/alarms/{alarm_id}/status` — JSON gövdesi `{"status":"acknowledged"}`.

Olmayan kayıt `404`, geçersiz gövde/durum `400` döndürür. Durum değişikliği `trg_alarm_status_audit` tetikleyicisi kuruluysa `alarm_audit_logs` tablosuna kaydedilir.

## OpenAQ aktarımı

### Konumun güncel ölçümlerini aktar

`POST /api/import/openaq/{location_id}`

Anahtar ayarlı değilse endpoint `200` ile `{"status":"disabled","record_count":0}` döndürür; bu yanıt canlı veri çekildiği anlamına gelmez. Aktarım sonucu `success`, `partial` veya hata durumudur. Tekrarlanan ölçümler mevcut benzersiz kaynak/zaman kısıtları ile atlanır ve sonuç `data_import_logs` tablosuna yazılır.

OpenAQ v3 resmi şemasına göre son ölçümde `sensorsId`, `datetime.utc`, `value` ve `locationsId` bulunur. Sensörün parametre adı, görüntü adı ve birimi aynı konumun `/sensors` yanıtındaki `id` ve `parameter` nesnesiyle eşleştirilir. Kimliği eşleşmeyen veya geçersiz ölçüm atlanır. Kaynaklar: [Latest](https://docs.openaq.org/resources/latest), [Sensors](https://docs.openaq.org/resources/sensors), [Locations](https://docs.openaq.org/resources/locations), [API key](https://docs.openaq.org/using-the-api/api-key).

### Aktarım günlüklerini listele

`GET /api/import/logs` — son 100 kayıt.

## Hata kodları

- `400`: Geçersiz JSON, alan veya durum değeri
- `404`: İstenen kayıt/konum bulunamadı
- `502`: OpenAQ isteği veya aktarım hatası
- `503`: MySQL bağlantısı kullanılamıyor
- `500`: Beklenmeyen sunucu hatası

Hata yanıtları parola, API anahtarı veya ham veritabanı hata metni içermez.

## Yerel yapılandırma

MySQL ayarlarını proje kökündeki `.env` dosyasına koyun; veritabanı adı `safi_air_quality` olmalıdır. Gerçek OpenAQ anahtarını kendi OpenAQ hesabınızdan alın ve yalnızca `.env` içinde `OPENAQ_API_KEY=...` olarak tanımlayın. `.env` Git'e eklenmemelidir. Bu kontrol sırasında anahtar ayarlı olmadığı için canlı aktarım yapılmadı; sentetik veriler canlı veri olarak raporlanmamalıdır.
