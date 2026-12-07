# API Tasarımı

## Sayfa rotaları
- `/` Gösterge paneli
- `/stations/` İstasyonlar
- `/measurements/` Ölçümler
- `/alarms/` Alarmlar

## Planlanan JSON API uçları
- `GET /api/stations`
- `GET /api/measurements`
- `GET /api/measurements/summary`
- `GET /api/alarms`
- `PATCH /api/alarms/<alarm_id>`
- `POST /api/import`

Tüm uçlar girdiyi doğrulayacak, SQL'i parametreli sorgularla çalıştıracaktır. İlk sürümde gerçek OpenAQ isteği veya veritabanı bağlantısı uygulanmamıştır.
