import pytest
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_docs():
    r = client.get("/openapi.json")
    assert r.status_code == 200
