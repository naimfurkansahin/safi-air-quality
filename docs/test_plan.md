# Test Planı

## Otomatik test kapsamı
- Flask uygulama fabrikası, dashboard ve sayfa rotaları.
- Repository parametreli sorguları, commit/rollback ve bağlantı temizliği.
- CRUD alan doğrulaması, alarm durumları ve geçersiz sonlu olmayan sayısal değerler.
- OpenAQ istemci anahtarsız modu, yetkilendirme, rate limit, HTTP hata, timeout ve JSON hatası.
- OpenAQ v3 `sensorsId`, `datetime.utc` ve sensör `parameter` eşleştirmesini kullanan sahte istemci testi.
- API anahtarsız aktarım ve hatalı/olmayan alarm istekleri.

## Ortam entegrasyon kontrolleri
- Gerçek MySQL bağlantısı ve metadata sorguları `tests/test_mysql_connection.py` içindedir; `.env` varsa çalışır.
- Salt okunur kurulum kontrolü `database/09_test_queries.sql` içindeki information_schema sorgularıyla yapılabilir.
- MySQL verisi değiştiren SQL test bloğu ve canlı OpenAQ aktarımı otomatik test sırasında çalıştırılmamalıdır.
- Canlı API aktarımı ve routine/trigger çalıştırma, anahtar ve gerekli MySQL yetkileri sağlandıktan sonra ayrıca doğrulanmalıdır.
