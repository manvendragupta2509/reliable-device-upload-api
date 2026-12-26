from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == (
        "Reliable Device Upload API is running"
    )


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

from uuid import uuid4


def test_device_registration_and_authentication():
    device_id = f"test_{uuid4().hex}"

    response = client.post(
        "/devices/register",
        json={
            "device_id": device_id,
            "owner_id": "test_owner"
        }
    )

    assert response.status_code == 201

    data = response.json()
    assert data["device_id"] == device_id
    assert data["is_active"] is True
    assert "api_key" in data

    auth_response = client.get(
        "/devices/me",
        headers={
            "x-device-id": device_id,
            "x-api-key": data["api_key"]
        }
    )

    assert auth_response.status_code == 200
    assert auth_response.json()["device_id"] == device_id

def test_invalid_api_key():
    device_id = f"test_{uuid4().hex}"

    response = client.post(
        "/devices/register",
        json={
            "device_id": device_id,
            "owner_id": "test_owner"
        }
    )

    assert response.status_code == 201

    response = client.get(
        "/devices/me",
        headers={
            "x-device-id": device_id,
            "x-api-key": "invalid_api_key"
        }
    )

    assert response.status_code == 401


def test_duplicate_device_registration():
    device_id = f"test_{uuid4().hex}"

    payload = {
        "device_id": device_id,
        "owner_id": "test_owner"
    }

    first_response = client.post(
        "/devices/register", json=payload
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/devices/register", json=payload
    )

    assert second_response.status_code == 409

def test_bookmark_upload():
    device_id = f"test_{uuid4().hex}"

    registration = client.post(
        "/devices/register",
        json={
            "device_id": device_id,
            "owner_id": "test_owner"
        }
    )

    assert registration.status_code == 201

    headers = {
        "x-device-id": device_id,
        "x-api-key": registration.json()["api_key"]
    }

    response = client.post(
        "/bookmarks/upload",
        headers=headers,
        json={
            "event_id": "event001",
            "content": "Test bookmark"
        }
    )

    assert response.status_code == 201
    assert response.json()["status"] == "uploaded"


def test_duplicate_bookmark():
    device_id = f"test_{uuid4().hex}"

    registration = client.post(
        "/devices/register",
        json={
            "device_id": device_id,
            "owner_id": "test_owner"
        }
    )

    assert registration.status_code == 201

    headers = {
        "x-device-id": device_id,
        "x-api-key": registration.json()["api_key"]
    }

    payload = {
        "event_id": "event001",
        "content": "Duplicate test bookmark"
    }

    first = client.post(
        "/bookmarks/upload",
        headers=headers,
        json=payload
    )

    assert first.status_code == 201
    assert first.json()["status"] == "uploaded"

    second = client.post(
        "/bookmarks/upload",
        headers=headers,
        json=payload
    )

    assert second.status_code in (200, 201)
    assert second.json()["status"] == "duplicate"

    bookmarks = client.get(
        "/bookmarks",
        headers=headers
    )

    assert bookmarks.status_code == 200
    assert bookmarks.json()["total"] == 1
def test_conflicting_bookmark_content():
    device_id = f"test_{uuid4().hex}"

    registration = client.post(
        "/devices/register",
        json={
            "device_id": device_id,
            "owner_id": "test_owner"
        }
    )

    assert registration.status_code == 201

    headers = {
        "x-device-id": device_id,
        "x-api-key": registration.json()["api_key"]
    }

    first = client.post(
        "/bookmarks/upload",
        headers=headers,
        json={
            "event_id": "event001",
            "content": "Original content"
        }
    )

    assert first.status_code == 201

    second = client.post(
        "/bookmarks/upload",
        headers=headers,
        json={
            "event_id": "event001",
            "content": "Different content"
        }
    )

    assert second.status_code == 409


def test_device_bookmark_isolation():
    device1 = f"test_{uuid4().hex}"
    device2 = f"test_{uuid4().hex}"

    reg1 = client.post(
        "/devices/register",
        json={
            "device_id": device1,
            "owner_id": "owner1"
        }
    )

    reg2 = client.post(
        "/devices/register",
        json={
            "device_id": device2,
            "owner_id": "owner2"
        }
    )

    assert reg1.status_code == 201
    assert reg2.status_code == 201

    headers1 = {
        "x-device-id": device1,
        "x-api-key": reg1.json()["api_key"]
    }

    headers2 = {
        "x-device-id": device2,
        "x-api-key": reg2.json()["api_key"]
    }

    upload = client.post(
        "/bookmarks/upload",
        headers=headers1,
        json={
            "event_id": "event001",
            "content": "Private bookmark"
        }
    )

    assert upload.status_code == 201

    response1 = client.get(
        "/bookmarks", headers=headers1
    )

    response2 = client.get(
        "/bookmarks", headers=headers2
    )

    assert response1.status_code == 200
    assert response2.status_code == 200

    assert response1.json()["total"] == 1
    assert response2.json()["total"] == 0