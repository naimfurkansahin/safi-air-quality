# SÂFÎ — Akıllı Hava Kalitesi İzleme Sistemi

SÂFÎ, OpenAQ API v3 üzerinden kamuya açık hava kalitesi istasyonlarından elde edilen ölçümleri MySQL veritabanında saklayan, zaman serilerini analiz eden ve yapılandırılabilir kurallara göre alarm oluşturan üniversite Veritabanı Uygulamaları projesidir.

> Önemli: Bu proje fiziksel sensör içermemektedir. OpenAQ verileri kamuya açık izleme istasyonlarının ölçümleridir. Gerektiğinde kullanılan sentetik gösterim verileri açıkça sentetik olarak işaretlenecektir.

## Teknolojiler

- Python 3 ve Flask
- MySQL 8.x
- HTML, CSS ve JavaScript
- Chart.js (sonraki uygulama aşamasında)
- Requests ve python-dotenv
- mysql-connector-python
- pytest

## Mevcut durum

- Flask dashboard ve istasyon, ölçüm, alarm sayfaları uygulanmıştır; ön yüz bu sayfalarda `/api` uçlarını çağırır.
- JSON API; istasyon, sensör, ölçüm, alarm durumu, OpenAQ aktarımı ve aktarım günlüğü uçlarını içerir.
- MySQL repository/servis katmanı parametreli sorgular ve havuzlanmış bağlantılar kullanır.
- Dokuz tablo, view, function, procedure ve trigger tanımları numaralı SQL dosyalarında mevcuttur. Bu kurulumda dokuz tablo ve dört view mevcut; function/procedure/trigger'lar henüz veritabanına yüklenmemiştir.
- OpenAQ istemcisi v3 ile uyumludur; gerçek API anahtarı olmadan canlı aktarım kapalı kalır.
- Örnek veritabanı kayıtları sentetiktir; canlı OpenAQ verisi değildir.

## Klasör yapısı

```text
app/          Flask uygulaması, rotalar, servisler, şablonlar ve statik dosyalar
database/     01–09 numaralı SQL kurulum dosyaları
docs/         kapsam, veritabanı, API ve test belgeleri
tests/        pytest testleri
report/       proje raporu çıktıları
```

## Önkoşullar

- Python 3.10 veya üzeri
- MySQL 8.x
- Git

## Kurulum

Windows PowerShell veya CMD terminalinde proje klasöründe çalışın:

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Ortam değişkenleri için `.env.example` dosyasını `.env` olarak kopyalayın ve gerçek verileri girin:

```bat
copy .env.example .env
```

`.env` dosyası Git'e eklenmemelidir. OpenAQ anahtarı yalnızca canlı veri aktarımı için gereklidir; başlangıç uygulaması anahtarsız çalışır.

## Veritabanını hazırlama

MySQL ayarları proje kökündeki gizli `.env` dosyasından okunur. Veritabanı `safi_air_quality` olarak yapılandırılmalıdır. Temiz bir kurulumda SQL dosyaları sırayla uygulanır; mevcut veritabanına dokunmadan nesne durumunu görmek için önce `database/09_test_queries.sql` içindeki information_schema sorgularını çalıştırın. `04`–`07` dosyaları nesneleri `DROP` edip yeniden oluşturur; uygulamadan önce uygun `CREATE ROUTINE`, `ALTER ROUTINE`, `CREATE VIEW` ve `TRIGGER` izinleri olduğundan emin olun.

```text
database/01_create_database.sql
database/02_create_tables.sql
database/03_constraints_indexes.sql
database/04_views.sql
database/05_functions.sql
database/06_procedures.sql
database/07_triggers.sql
database/08_seed_data.sql
database/09_test_queries.sql
```

`OPENAQ_API_KEY` isteğe bağlıdır. Anahtar yokken aktarım endpoint'i güvenli biçimde `disabled` döndürür; gerçek veri aktarıldığını iddia etmez.

## Uygulamayı çalıştırma

```bat
.venv\Scripts\python.exe run.py
```

Tarayıcıdan `http://127.0.0.1:5000` adresini açın.

## Testler

```bat
.venv\Scripts\python.exe -m pytest -q
```

## Veri kaynağı ve sentetik veriler

Gerçek veriler OpenAQ API v3 üzerinden elde edilen kamuya açık istasyon ölçümleridir. API anahtarı veya API yanıtı olmayan durumlarda uygulama başarı iddiasında bulunmaz. Sentetik gösterim verileri varsa kaynak tipi olarak sentetik gösterilir ve resmî ölçüm veya gerçek istasyon verisi olarak sunulmaz.