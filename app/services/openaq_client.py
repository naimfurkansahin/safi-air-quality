"""OpenAQ API v3 istemci taslağı.

İlk aşamada gerçek ağ isteği yapılmaz. API entegrasyonu belge doğrulaması
ve hata senaryoları uygulandıktan sonra tamamlanacaktır.
"""


class OpenAQClient:
    def __init__(self, api_key="", base_url="https://api.openaq.org/v3"):
        self.api_key = api_key
        self.base_url = base_url

    def is_configured(self):
        return bool(self.api_key)

    def status(self):
        if not self.is_configured():
            return "OpenAQ API anahtarı ayarlanmadı; uygulama anahtarsız başlatılabilir."
        return "OpenAQ istemcisi yapılandırıldı; canlı import henüz uygulanmadı."
