"""MySQL bağlantı havuzu ve güvenli bağlantı yardımcıları."""

from contextlib import contextmanager
import logging
import os
import threading

import mysql.connector
from dotenv import load_dotenv


load_dotenv()

logger = logging.getLogger(__name__)

_pool = None
_pool_lock = threading.Lock()


class DatabaseConnectionError(RuntimeError):
    """Kullanıcıya güvenli biçimde gösterilebilen bağlantı hatası."""


_REQUIRED_SETTINGS = ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD")


def _database_config():
    missing = [name for name in _REQUIRED_SETTINGS if not os.getenv(name)]
    if missing:
        return None, "Eksik MySQL ortam değişkenleri."

    try:
        port = int(os.environ["DB_PORT"])
        pool_size = int(os.getenv("DB_POOL_SIZE", "5"))
        connection_timeout = int(os.getenv("DB_CONNECTION_TIMEOUT", "5"))
    except ValueError:
        return None, "MySQL port, zaman aşımı veya havuz boyutu ayarı geçerli değil."

    if pool_size < 1:
        return None, "MySQL havuz boyutu sıfırdan büyük olmalıdır."
    if connection_timeout < 1:
        return None, "MySQL bağlantı zaman aşımı sıfırdan büyük olmalıdır."

    return {
        "host": os.environ["DB_HOST"],
        "port": port,
        "database": os.environ["DB_NAME"],
        "user": os.environ["DB_USER"],
        "password": os.environ["DB_PASSWORD"],
        "connection_timeout": connection_timeout,
        "pool_name": os.getenv("DB_POOL_NAME", "safi_app_pool"),
        "pool_size": pool_size,
        "pool_reset_session": True,
    }, None


def _safe_connection_message(error):
    error_code = getattr(error, "errno", None)

    if error_code == 1045:
        return "MySQL kullanıcı adı veya şifresi reddedildi."
    if error_code == 1049:
        return "Belirtilen MySQL veritabanı bulunamadı."
    if error_code == 2003:
        return "MySQL sunucusuna bağlanılamadı."
    if error_code == 2006:
        return "MySQL sunucusuyla bağlantı kesildi."

    return "MySQL bağlantısı oluşturulamadı."


def _get_pool():
    global _pool

    if _pool is not None:
        return _pool

    with _pool_lock:
        if _pool is not None:
            return _pool

        config, error = _database_config()
        if error:
            raise DatabaseConnectionError(error)

        try:
            _pool = mysql.connector.pooling.MySQLConnectionPool(**config)
        except mysql.connector.Error as exc:
            logger.error("MySQL bağlantı havuzu oluşturulamadı; MySQL hata kodu: %s", getattr(exc, "errno", "unknown"))
            raise DatabaseConnectionError(_safe_connection_message(exc)) from exc

    return _pool


@contextmanager
def get_db_connection():
    """Havuzdan bağlantı verir; kullanılınca güvenle havuza geri döndürür."""

    connection = None
    try:
        pool = _get_pool()
        connection = pool.get_connection()
        yield connection
    except DatabaseConnectionError:
        raise
    except mysql.connector.Error as exc:
        logger.error("MySQL işlemi başarısız; MySQL hata kodu: %s", getattr(exc, "errno", "unknown"))
        raise DatabaseConnectionError(_safe_connection_message(exc)) from exc
    finally:
        if connection is not None:
            try:
                connection.close()
            except mysql.connector.Error:
                logger.error("MySQL bağlantısı havuza güvenli biçimde geri verilemedi.")


def check_db_connection():
    """Flask'e bağımlı olmadan SELECT 1 ile MySQL bağlantısını doğrular."""

    cursor = None
    try:
        with get_db_connection() as connection:
            cursor = connection.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.execute("SELECT DATABASE()")
            row = cursor.fetchone()
            database_name = row[0] if row else os.getenv("DB_NAME", "")

            return {
                "connected": True,
                "configured": True,
                "database": database_name,
                "message": "MySQL bağlantısı başarılı.",
            }
    except DatabaseConnectionError as exc:
        return {
            "connected": False,
            "configured": bool(os.getenv("DB_USER") and os.getenv("DB_PASSWORD")),
            "database": os.getenv("DB_NAME", ""),
            "message": str(exc),
        }
    finally:
        if cursor is not None:
            try:
                cursor.close()
            except mysql.connector.Error:
                logger.error("MySQL imleci kapatılamadı.")


def get_db_status():
    """Dashboard dahil mevcut çağıranlar için güvenli durum bilgisi döndürür."""

    status = check_db_connection()
    return {
        "configured": status["configured"],
        "message": status["message"] if status["connected"] else status["message"],
    }


def close_db_pool():
    """Test veya uygulama kapatma senaryoları için havuzu sıfırlar."""

    global _pool
    with _pool_lock:
        _pool = None
