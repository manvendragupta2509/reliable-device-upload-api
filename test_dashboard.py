from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_dashboard_page():
    response = client.get("/dashboard/")

    assert response.status_code == 200
    assert "DeviceSync" in response.text
    assert "Event Console" in response.text


def test_dashboard_css():
    response = client.get("/dashboard/style.css")

    assert response.status_code == 200
    assert "text/css" in response.headers["content-type"]
    assert "dark-mode" in response.text


def test_dashboard_javascript():
    response = client.get("/dashboard/script.js")

    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]
    assert "uploadBookmark" in response.text