"""MySQL bağlantı yardımcıları için başlangıç modülü.

İlk aşamada veritabanına otomatik bağlantı kurulmaz. Bağlantı işlevleri
sonraki uygulama aşamasında güvenli şekilde uygulanacaktır.
"""


def get_db_status():
    return {
        "configured": False,
        "message": "MySQL yapılandırması henüz etkin değil.",
    }
