"""OpenAQ API v3 istemcisi.

İlk aşamada gerçek ağ isteği yapılmaz. API entegrasyonu belge doğrulaması
ve hata senaryoları uygulandıktan sonra tamamlanacaktır.
"""

import os

import requests
from dotenv import load_dotenv

load_dotenv()


class OpenAQError(RuntimeError):
    """API hatası için kullanıcıya güvenli mesaj taşıyan istisna."""


class OpenAQClient:
    def __init__(self, api_key=None, base_url=None, session=None, timeout=10):
        self.api_key = api_key if api_key is not None else os.getenv("OPENAQ_API_KEY", "")
        self.base_url = (base_url or os.getenv("OPENAQ_BASE_URL", "https://api.openaq.org/v3")).rstrip("/")
        self.session = session or requests.Session()
        self.timeout = timeout

    def is_configured(self):
        return bool(self.api_key)

    def status(self):
        if not self.is_configured():
            return "OpenAQ API anahtarı ayarlanmadı; canlı aktarım devre dışı."
        return "OpenAQ istemcisi yapılandırıldı; canlı aktarım kullanılabilir."

    def _get(self, path, params=None):
        if not self.is_configured():
            raise OpenAQError("OpenAQ API anahtarı yapılandırılmamış.")

        headers = {"X-API-Key": self.api_key, "Accept": "application/json"}
        try:
            response = self.session.get(
                f"{self.base_url}/{path.lstrip('/')}",
                params=params or {},
                headers=headers,
                timeout=self.timeout,
            )
        except requests.Timeout:
            raise OpenAQError("OpenAQ isteği zaman aşımına uğradı.")
        except requests.RequestException:
            raise OpenAQError("OpenAQ hizmetine bağlanılamadı.")

        if response.status_code == 429:
            raise OpenAQError("OpenAQ hız sınırına ulaşıldı.")
        if response.status_code in (401, 403):
            raise OpenAQError("OpenAQ API anahtarı reddedildi.")
        if response.status_code >= 400:
            raise OpenAQError("OpenAQ API isteği başarısız oldu.")

        try:
            payload = response.json()
        except ValueError:
            raise OpenAQError("OpenAQ geçerli JSON yanıtı vermedi.")

        if not isinstance(payload, dict):
            raise OpenAQError("OpenAQ yanıt biçimi beklenen JSON nesnesi değil.")

        return payload

    def get_locations(self, limit=100, page=1, country=None):
        params = {"limit": max(1, min(int(limit), 1000)), "page": max(1, int(page))}
        if country:
            country_value = str(country).strip()
            if country_value.isdigit():
                params["countries_id"] = int(country_value)
            elif len(country_value) == 2 and country_value.isalpha():
                params["iso"] = country_value.upper()
            else:
                raise OpenAQError("OpenAQ ülke filtresi iki harfli ISO kodu veya ülke kimliği olmalıdır.")
        return self._get("locations", params)

    def get_location(self, location_id):
        return self._get(f"locations/{int(location_id)}")

    def get_location_sensors(self, location_id):
        return self._get(f"locations/{int(location_id)}/sensors")

    def get_location_latest(self, location_id):
        return self._get(f"locations/{int(location_id)}/latest")
