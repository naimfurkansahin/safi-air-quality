import os

import pytest

from app.db import check_db_connection, close_db_pool


@pytest.mark.skipif(
    not all(os.getenv(name) for name in (
        "DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"
    )),
    reason="Gerçek MySQL entegrasyon testi için DB ortam değişkenleri gerekli.",
)
def test_mysql_connection():
    close_db_pool()

    status = check_db_connection()

    assert status["connected"] is True
    assert status["database"] == os.environ["DB_NAME"]
    print(f"Bağlantı durumu: başarılı | Veritabanı: {status['database']}")

    close_db_pool()
