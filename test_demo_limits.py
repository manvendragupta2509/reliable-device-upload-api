from fastapi import FastAPI
from fastapi.testclient import TestClient
from demo_limits import DemoLimitsMiddleware


def create_test_client():
    app = FastAPI()

    app.add_middleware(DemoLimitsMiddleware)

    @app.get("/devices/me")
    def device():
        return {"status": "ok"}

    @app.post("/bookmarks/upload")
    def upload():
        return {"status": "uploaded"}

    return TestClient(app)


def test_normal_request():
    client = create_test_client()

    response = client.get("/devices/me")

    assert response.status_code == 200


def test_request_size_limit():
    client = create_test_client()

    response = client.post(
        "/bookmarks/upload",
        json={"content": "x" * 9000}
    )

    assert response.status_code == 413


def test_rate_limit():
    client = create_test_client()

    for _ in range(30):
        response = client.get("/devices/me")
        assert response.status_code == 200

    response = client.get("/devices/me")

    assert response.status_code == 429