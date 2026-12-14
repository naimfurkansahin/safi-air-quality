# API Tasarımı

## Sayfa rotaları
- `/` Gösterge paneli
- `/stations/` İstasyonlar
- `/measurements/` Ölçümler
- `/alarms/` Alarmlar

## Uygulanan JSON API uçları
- `GET/POST /api/stations`; `GET/PATCH /api/stations/<station_id>`
- `GET/POST /api/sensors`; `GET/PATCH /api/sensors/<sensor_id>`
- `GET/POST /api/measurements`; `GET/PATCH /api/measurements/<measurement_id>`
- `GET /api/alarms`; `GET /api/alarms/<alarm_id>`; `PATCH /api/alarms/<alarm_id>/status`
- `POST /api/import/openaq/<location_id>`
- `GET /api/import/logs`

Parametreli sorgular repository katmanındadır. API yanıt biçimi, istek alanları, hata kodları ve OpenAQ eşleştirmesi için proje kökündeki `API.md` dosyasına bakın. MySQL ve OpenAQ durumları ortam yapılandırmasına bağlıdır; OpenAQ anahtarı olmadan canlı aktarım devre dışıdır.
