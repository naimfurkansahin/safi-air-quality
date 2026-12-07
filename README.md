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

## Mevcut ilk iskelet

- MySQL olmadan açılan Türkçe dashboard
- İstasyon, ölçüm ve alarm sayfa rota taslakları
- Temel 3NF veritabanı tablo taslağı
- SQL dosyaları için numaralı çalışma sırası
- OpenAQ istemci, veri aktarıcı ve analiz modülleri için başlangıç dosyaları
- Temel Flask testleri

Görünüm, fonksiyon, prosedür, tetik, canlı veri aktarımı ve JSON API uçları henüz tam olarak uygulanmamış veya test edilmemiştir.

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
- MySQL 8.x (veritabanı özellikleri geliştirildiğinde kullanılacaktır)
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

MySQL kurulumu kullanıcının ortamında ayrı olarak yapılmalıdır. SQL dosyaları sırasıyla çalıştırılmalıdır:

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

İlk sürümde 04–07 numaralı nesneler henüz tamamlanmamıştır.

## Uygulamayı çalıştırma

```bat
python run.py
```

Tarayıcıdan `http://127.0.0.1:5000` adresini açın.

## Testler

```bat
pytest -q
```

## Veri kaynağı ve sentetik veriler

Gerçek veriler OpenAQ API v3 üzerinden elde edilen kamuya açık istasyon ölçümleridir. API anahtarı veya API yanıtı olmayan durumlarda uygulama başarı iddiasında bulunmaz. Sentetik gösterim verileri varsa kaynak tipi olarak sentetik gösterilir ve resmî ölçüm veya gerçek istasyon verisi olarak sunulmaz.