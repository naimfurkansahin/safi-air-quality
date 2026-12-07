def test_database_schema_files_exist():
    """İlk aşamada varlık iskeletlerinin mevcut olup olmadığını kontrol eder."""
    from pathlib import Path

    database_dir = Path(__file__).resolve().parents[1] / "database"
    sql_files = list(database_dir.glob("*.sql"))

    assert len(sql_files) == 9
