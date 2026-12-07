# Proje Kapsamı

SÂFÎ; OpenAQ API v3 üzerinden açık olarak sunulan istasyon ölçümlerini MySQL'de saklayan, zaman serilerini gösteren ve yapılandırılabilir iş kurallarına göre alarm üreten bir Flask uygulamasıdır.

## Kapsamdaki özellikler
- Açık izleme istasyonları ve sensör yetenekleri
- Zaman damgalı ölçüm depolama
- MySQL görünüm, fonksiyon, prosedür ve tetik uygulaması
- Gösterge paneli, istasyon, ölçüm ve alarm arayüzleri
- API anahtarı olmadan başlatılabilen başlangıç uygulaması

## Açık sınırlar
- Sistem fiziksel sensör değildir.
- OpenAQ ölçümleri kamuya açık istasyonlara ait veridir.
- Sentetik veriler yalnızca açıkça "sentetik" olarak işaretlenecektir.
- Eşik değerleri resmî sağlık sınırı olarak sunulmayacaktır.
