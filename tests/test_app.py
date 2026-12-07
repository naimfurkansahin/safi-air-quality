from app import create_app


def test_dashboard_returns_ok_without_database():
    app = create_app({"TESTING": True})
    client = app.test_client()

    response = client.get("/")

    assert response.status_code == 200
    assert "Hava Kalitesi Gösterge Paneli" in response.get_data(as_text=True)


def test_initial_pages_are_available():
    app = create_app({"TESTING": True})
    client = app.test_client()

    assert client.get("/stations/").status_code == 200
    assert client.get("/measurements/").status_code == 200
    assert client.get("/alarms/").status_code == 200
