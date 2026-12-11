import os

import mysql.connector
import pytest
from dotenv import load_dotenv


load_dotenv()


def test_mysql_connection():
    required = ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD")
    missing = [name for name in required if not os.getenv(name)]

    if missing:
        raise AssertionError(
            "Eksik ortam değişkenleri: " + ", ".join(missing)
        )

    try:
        port = int(os.environ["DB_PORT"])
    except ValueError:
        raise AssertionError("DB_PORT geçerli bir sayı değil.")

    try:
        connection = mysql.connector.connect(
            host=os.environ["DB_HOST"],
            port=port,
            database=os.environ["DB_NAME"],
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            connection_timeout=5,
        )
    except mysql.connector.Error as exc:
        error_code = getattr(exc, "errno", None)

        if error_code == 1045:
            message = "MySQL kullanıcı adı veya şifresi reddedildi."
        elif error_code == 1049:
            message = "Belirtilen MySQL veritabanı bulunamadı."
        elif error_code == 2003:
            message = "MySQL sunucusuna bağlanılamadı; sunucuyu ve portu kontrol edin."
        else:
            message = "MySQL bağlantısı oluşturulamadı."

        pytest.fail(message)

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.execute("SELECT DATABASE()")
            database_name = cursor.fetchone()[0]

        assert database_name == os.environ["DB_NAME"]
        print(f"Bağlantı durumu: başarılı | Veritabanı: {database_name}")
    finally:
        connection.close()
